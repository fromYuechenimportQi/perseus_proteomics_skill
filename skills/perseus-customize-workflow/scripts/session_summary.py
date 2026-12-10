"""Summarize a Perseus session without opening its inputs or running activities."""

from collections import Counter
from pathlib import PureWindowsPath
import re
from xml.etree import ElementTree as ET


ABSOLUTE_PATH = re.compile(r"[A-Za-z]:[\\/]|\\\\|(?<![\w.])/[^/\s]+")
NAMED_SELECTIONS = {"First group (right)", "Second group (left)", "Values", "Additional sources"}


def inline(value):
    text = " ".join(value.split()).replace("`", "ˋ")
    if ABSOLUTE_PATH.search(text):
        text = "已记录本机路径"
    if len(text) > 120:
        text = text[:117] + "…"
    return f"`{text}`"


def file_reference(value):
    name = PureWindowsPath(value.strip()).name
    return inline(name) if name else "未填写路径"


def parameter_notes(container):
    if container is None:
        return
    for param in container.findall("./ParameterGroup/*"):
        name = param.get("Name", param.tag)
        label = inline(name)
        raw_value = param.findtext("Value") or ""
        value = raw_value.strip()
        options = param.findall("./Values/Item")
        branch = None

        if param.tag == "PerseusLoadMatrixParamWf":
            fields = raw_value.splitlines()
            if fields:
                roles = ("表达列", "数值注释", "分类注释", "文本注释", "多数值注释")
                counts = [
                    f"{role} {sum(bool(index.strip()) for index in field.split(';'))}"
                    for role, field in zip(roles, fields[2:7])
                ]
                suffix = f"（{', '.join(counts)}）" if counts else ""
                yield f"输入矩阵 {file_reference(fields[0])}{suffix}"
            else:
                yield "输入矩阵未填写路径"
        elif param.tag.startswith(("FileParam", "FolderParam")) and value:
            yield f"{label} = {file_reference(value)}"
        elif param.tag.startswith("SingleChoice") and value:
            branches = param.findall("./SubParams/Parameters")
            if value.isdecimal():
                index = int(value)
                if index < len(options):
                    choice = (options[index].text or "").strip()
                    if choice:
                        display = file_reference(choice) if name == "Source" else inline(choice)
                        yield f"{label} = {display}"
                else:
                    yield f"{label} 选择索引 {index}"
                if index < len(branches):
                    branch = branches[index]
        elif param.tag.startswith("MultiChoice"):
            items = param.findall("./Value/Item")
            if items:
                selected = []
                if name in NAMED_SELECTIONS:
                    for item in items[:5]:
                        index = (item.text or "").strip()
                        if index.isdecimal() and int(index) < len(options):
                            option = options[int(index)].text or ""
                            if option.strip():
                                selected.append(file_reference(option) if name == "Additional sources" else inline(option))
                remainder = "、…" if len(selected) < len(items) else ""
                choices = f"（{'、'.join(selected)}{remainder}）" if selected else ""
                yield f"{label} 选中 {len(items)} 项{choices}"
        elif param.tag.startswith("Dictionary"):
            groups = Counter(
                label.text for label in param.findall("./Value/Dictionary/Item/Value/string")
                if label.text
            )
            if groups:
                examples = "、".join(f"{inline(group)} {n} 个" for group, n in groups.most_common(5))
                yield f"{label} 共 {len(groups)} 类、{sum(groups.values())} 项（{examples}）"
        elif value and (param.tag.startswith(("Bool", "Int", "Double", "Float")) or name in {
            "Transformation", "Row name", "Suffix",
        }):
            yield f"{label} = {inline(value)}"
            if value.casefold() in {"true", "false"}:
                branch_name = "SubParamsTrue" if value.casefold() == "true" else "SubParamsFalse"
                branch = param.find(f"./{branch_name}/Parameters")

        if branch is not None:
            yield from parameter_notes(branch)


def node_description(index, node):
    parts = [f"节点 {index + 1}"]
    for field in ("Name", "TypeName"):
        value = (node.findtext(field) or "").strip()
        if value:
            parts.append(inline(value))
    return " ".join(parts)


def connection_notes(root, nodes):
    sources = root.findall("./EdgeFromNode/int")
    targets = root.findall("./EdgeToNode/int")
    edges = root.findall("./Edges/WorkflowEdgeXml")
    if len(sources) != len(targets):
        return ["连线端点数组长度不一致，请在 Perseus 核对连接。"]
    if not sources:
        return ["XML 未记录可读的连线端点。"]

    notes = []
    invalid_count = 0
    for index, (source, target) in enumerate(zip(sources, targets)):
        try:
            left, right = int(source.text or ""), int(target.text or "")
        except ValueError:
            invalid_count += 1
            continue
        if not (0 <= left < len(nodes) and 0 <= right < len(nodes)):
            invalid_count += 1
            continue
        ports = ""
        if len(edges) == len(sources):
            output = edges[index].findtext("FromOutputIndex", "").strip()
            incoming = edges[index].findtext("ToInputIndex", "").strip()
            if output.isdecimal() and incoming.isdecimal():
                ports = f"（输出端口 {output} → 输入端口 {incoming}）"
        notes.append(f"- 节点 {left + 1} → 节点 {right + 1}{ports}")
    if invalid_count:
        notes.append(f"有 {invalid_count} 条连线的端点无法解析，请在 Perseus 核对连接。")
    return notes


def summarize_session(content: bytes, filename: str) -> str:
    try:
        root = ET.fromstring(content)
    except (ET.ParseError, LookupError) as exc:
        raise ValueError(f"无法解析 XML（{exc}）") from exc
    for element in root.iter():
        element.tag = element.tag.rsplit("}", 1)[-1]
    if root.tag != "WorkflowDataXml":
        raise ValueError("Perseus 会话 XML 的根元素应为 WorkflowDataXml")
    nodes = root.findall("./Nodes/WorkflowNodeXml")
    if not any((node.findtext("Name") or "").strip() for node in nodes):
        raise ValueError("会话中没有可识别的工作流节点")

    header = [f"# {inline(filename)}", ""]
    version = (root.findtext("Version") or "").strip()
    if version:
        header.extend([f"Perseus 会话版本 {inline(version)}。", ""])
    lines = header + ["## 活动与矩阵", ""]
    for index, node in enumerate(nodes):
        lines.append(f"- {node_description(index, node)}")
        for note in parameter_notes(node.find("Parameters")):
            lines.append(f"  - {note}")
        for analysis in node.findall("./Analyses/AnalysisInfoXml"):
            name = (analysis.findtext("Name") or "").strip()
            if name:
                lines.append(f"  - 附加分析 {inline(name)}")
                for note in parameter_notes(analysis.find("Parameters")):
                    lines.append(f"    - {note}")
    lines.extend(["", "## 会话连线", "", *connection_notes(root, nodes), ""])
    return "\n".join(lines)
