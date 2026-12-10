"""Write the graph and parameter elements used by Perseus 3.0.1.0 sessions."""

from pathlib import Path
import xml.etree.ElementTree as ET


def element(parent, tag, value=None):
    child = ET.SubElement(parent, tag)
    if value is not None:
        child.text = str(value)
    return child


def parameters():
    return ET.Element("Parameters")


def parameter_group(parent):
    return ET.SubElement(parent, "ParameterGroup", Name="", CollapsedDefault="false")


def parameter(group, kind, name, value=None, *, assembly="BaseLibS"):
    version = {"BaseLib": "0.0.0.0", "BaseLibS": "2.8.1.0"}[assembly]
    type_name = f"{assembly}.Param.{kind}, {assembly}, Version={version}, Culture=neutral, PublicKeyToken=null"
    param = ET.SubElement(group, kind, Type=type_name, Name=name)
    element(param, "Value", value)
    return param


def choices(param, values):
    options = element(param, "Values")
    for value in values:
        element(options, "Item", value)
    return param


def single_choice(group, name, index, values):
    return choices(parameter(group, "SingleChoiceParamWf", name, index), values)


def multi_choice(group, name, indices, values):
    param = parameter(group, "MultiChoiceParamWf", name, assembly="BaseLib")
    param.set("Repeats", "false")
    for index in indices:
        element(param.find("Value"), "Item", index)
    return choices(param, values)


def choice_branches(group, name, index, values):
    param = parameter(group, "SingleChoiceWithSubParamsWf", name, index, assembly="BaseLib")
    choices(param, values)
    branches = element(param, "SubParams")
    return [parameter_group(element(branches, "Parameters")) for _ in values]


class Session:
    """Build a matrix workflow in topological order. Node indexes and matrix IDs are independent."""

    def __init__(self):
        self.root = ET.Element("WorkflowDataXml")
        self.nodes = element(self.root, "Nodes")
        self.edges = element(self.root, "Edges")
        self.edge_from = element(self.root, "EdgeFromNode")
        self.edge_to = element(self.root, "EdgeToNode")
        self.inputs = element(self.root, "NodesInputEdges")
        self.outputs = element(self.root, "NodesOutputEdges")
        self.serial = 0

    def _node(self, kind, name, params=None, *, matrix_id=0, input_id=-1):
        index = len(self.nodes)
        fill, line = {
            "LoadNode": (-32, -10496),
            "DataNode": (-2031617, -10185235),
            "ProcessingNode": (-983056, -14513374),
            "ExportNode": (-983056, -14513374),
        }[kind]
        node = element(self.nodes, "WorkflowNodeXml")
        for tag, value in (
            ("TypeName", kind), ("Name", name), ("FillColor", fill), ("LineColor", line),
            ("DataType", 0), ("X", 30), ("Y", 30 + 38 * index),
        ):
            element(node, tag, value)
        if params is not None:
            node.append(params)
        element(node, "Id", matrix_id)
        element(node, "DataInId", input_id)
        element(node, "MatrixInId", -1)
        element(self.inputs, "ArrayOfInt")
        element(self.outputs, "ArrayOfArrayOfInt")
        return index

    def _connect(self, source, target, port=0):
        edge_index = len(self.edges)
        edge = element(self.edges, "WorkflowEdgeXml")
        element(edge, "DataType", 0)
        element(edge, "FromOutputIndex", port)
        element(edge, "ToInputIndex", 0)
        element(self.edge_from, "int", source)
        element(self.edge_to, "int", target)
        element(self.inputs[target], "int", edge_index)
        while len(self.outputs[source]) <= port:
            element(self.outputs[source], "ArrayOfInt")
        element(self.outputs[source][port], "int", edge_index)

    def _new_matrix(self, source, port):
        self.serial += 1
        matrix = self._node("DataNode", f"matrix{self.serial}", matrix_id=self.serial)
        self._connect(source, matrix, port)
        return matrix

    def _consume_matrix(self, source, kind, name, params):
        if self.nodes[source].findtext("TypeName") != "DataNode":
            raise ValueError("An activity must consume a DataNode.")
        activity = self._node(kind, name, params, input_id=self.nodes[source].findtext("Id"))
        self._connect(source, activity)
        return activity

    def load(self, name, params):
        return self._new_matrix(self._node("LoadNode", name, params), 0)

    def process(self, source, name, params, *, outputs=1):
        activity = self._consume_matrix(source, "ProcessingNode", name, params)
        return tuple(self._new_matrix(activity, port) for port in range(outputs))

    def export(self, source, name, params):
        self._consume_matrix(source, "ExportNode", name, params)

    def write(self, destination):
        # Keep the graph independent from display/session metadata on repeated writes.
        root = ET.Element(self.root.tag)
        root.extend(self.root)
        for tag, value in (
            ("Width", 290), ("Height", 70 + 38 * len(self.nodes)), ("Serial", self.serial),
            ("Version", "3.0.1.0"), ("Keys", None), ("Values", None),
            ("LegendColors", None), ("LegendTexts", None), ("ShowLegend", "false"),
            ("LegendTitle", "Legend"), ("ColorActivityNodes", "true"),
        ):
            element(root, tag, value)
        ET.indent(root)
        with Path(destination).open("xb") as handle:
            ET.ElementTree(root).write(handle, encoding="utf-8", xml_declaration=True)
