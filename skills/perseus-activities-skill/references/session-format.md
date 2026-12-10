# Perseus 3.0.1.0 会话格式

`.session.xml` 记录节点、连接和参数，包括输入路径。计算后的矩阵存在 `.sps` 中。根元素为 `WorkflowDataXml`，使用 UTF-8，无默认 XML 命名空间。`.template.xml` 的根元素为 `Template`，对应另一条 CLI 路线。

## 图结构

把数据矩阵视为图中的一个节点。最短的导入和导出流程包含 `LoadNode → DataNode → ExportNode`。加入变换后是 `LoadNode → DataNode → ProcessingNode → DataNode → ExportNode`。

| 节点类型 | `Name` 示例 | 矩阵工作流中的连接 |
| --- | --- | --- |
| `LoadNode` | `Generic matrix upload` | 无输入，输出一个矩阵节点 |
| `DataNode` | `matrix1` | 来自上游活动，可连接多个下游活动 |
| `ProcessingNode` | `Transform` | 输入一个矩阵节点，按活动定义连接一个或多个输出矩阵节点 |
| `ExportNode` | `Generic matrix export` | 输入一个矩阵节点，无输出 |

`Nodes` 依拓扑顺序放置 `WorkflowNodeXml`。节点字段依次可写 `TypeName`、`Name`、`FillColor`、`LineColor`、`DataType`、`X`、`Y`、可选 `Parameters`、`Id`、`DataInId`、`MatrixInId`。矩阵的 `DataType` 是 `0`。活动名使用 Perseus 内部登记的原文。坐标与颜色控制布局。

边同时记录在以下五处。以两条边 `0 → 1`、`1 → 2` 为例：

```xml
<Edges>
  <WorkflowEdgeXml><DataType>0</DataType><FromOutputIndex>0</FromOutputIndex><ToInputIndex>0</ToInputIndex></WorkflowEdgeXml>
  <WorkflowEdgeXml><DataType>0</DataType><FromOutputIndex>0</FromOutputIndex><ToInputIndex>0</ToInputIndex></WorkflowEdgeXml>
</Edges>
<EdgeFromNode><int>0</int><int>1</int></EdgeFromNode>
<EdgeToNode><int>1</int><int>2</int></EdgeToNode>
<NodesInputEdges>
  <ArrayOfInt />
  <ArrayOfInt><int>0</int></ArrayOfInt>
  <ArrayOfInt><int>1</int></ArrayOfInt>
</NodesInputEdges>
<NodesOutputEdges>
  <ArrayOfArrayOfInt><ArrayOfInt><int>0</int></ArrayOfInt></ArrayOfArrayOfInt>
  <ArrayOfArrayOfInt><ArrayOfInt><int>1</int></ArrayOfInt></ArrayOfArrayOfInt>
  <ArrayOfArrayOfInt />
</NodesOutputEdges>
```

端点数组用 `Nodes` 中的零基位置。输入和输出数组则按节点列出 `Edges` 中的零基边号。输出进一步按零基端口分组。同一端口可以连向多个下游节点。双输出活动用不同的 `FromOutputIndex`，例如 `Two-sample tests` 的端口 0 为带统计列的蛋白矩阵，端口 1 为逐检验汇总表。

导入时 Perseus 根据边重建运行时连接，并按矩阵节点出现顺序重建 `Id`（从 1 开始）。生成器填入相应的 `DataInId` 以便人工检查。可参考生成器的 `Width`、`Height`、`Serial`、`Version` 和图例字段。空 `Keys` 与 `Values` 的新建会话已验证可运行。

## 导入一个 TSV

在 `LoadNode` 的 `Parameters/ParameterGroup` 下写 `Name="File"` 的 `PerseusLoadMatrixParamWf`，其 `Type` 为 `BaseLib.Param.PerseusLoadMatrixParamWf, BaseLib, Version=0.0.0.0, Culture=neutral, PublicKeyToken=null`。`Value` 恰有八行，空行保留：

| 行 | 字段 |
| --- | --- |
| 1 | 输入文件路径，推荐绝对路径 |
| 2 | 原始完整表头，用分号连接 |
| 3 | 表达列索引，用分号连接 |
| 4 | 数值注释列索引 |
| 5 | 分类注释列索引 |
| 6 | 文本注释列索引 |
| 7 | 多数值注释列索引 |
| 8 | 是否缩短表达列名，已验证 `False` |

所有索引用输入文件中的零基位置，包含未选择的列。如果表头为 `Protein IDs<TAB>Intensity A<TAB>LFQ intensity A<TAB>Reverse`，只选 LFQ 时第 3、5、6 行分别为 `2`、`3`、`0`。第 4、7 行留空。用 XML 库写入 `Value` 可正确转义路径和名称，避免格式化时对多行文本加空格。

在文件参数内，`Value` 后接空的 `<MainFilterParameters><ArrayOfParameters /></MainFilterParameters>` 和 `<NumericalFilterParameters><ArrayOfParameters /></NumericalFilterParameters>`。同一参数组还需 `BoolWithSubParamsWf` 的 `Limit rows`。完整可复用写法见 `scripts/protein_groups.py` 中的 `matrix_upload`。

## 活动参数与路径

参数的 `Type` 是实际 .NET 类型全名，`Name` 是插件读取的键。常见 XML 中 `StringParamWf`、`BoolParamWf`、`IntParamWf` 和 `SingleChoiceParamWf` 来自 `BaseLibS.Param`（程序集版本 `2.8.1.0`）。`MultiChoiceParamWf`、`SingleChoiceWithSubParamsWf`、`BoolWithSubParamsWf`、`FileParamWf` 和 `PerseusLoadMatrixParamWf` 来自 `BaseLib.Param`（程序集版本 `0.0.0.0`）。当使用 `--addStep` 产生的原生参数时，保留它输出的类型标识。

单选写整数 `<Value>0</Value>`，多选在 `Value` 下写若干 `Item` 整数，选项快照在 `Values/Item` 下。选择绑定上游矩阵的活动须核对上游列名、组的顺序及分类集合。带分支的参数在 `SubParams` 下为每个选项按相同顺序写一个 `Parameters`。布尔分支采用 `SubParamsFalse/Parameters` 和 `SubParamsTrue/Parameters`。可直接查看 [活动发现与扩展](activities.md) 的具体例子。

`--runSession` 使用载入节点中的路径，`--save` 指定计算后会话文件的基名。以下命令把会话中可识别的路径改到同一目录，保留文件基名，并写一个新 XML。检查改写后的载入、辅助输入和导出路径，因为文件参数会一起迁移。用不同名称的数据文件时需自己改写其路径。输入表头或质控值变化时，从新表重新生成。

```powershell
dotnet $cli --changeFolder 'old.session.xml' 'D:\analysis\new-data' 'relocated.session.xml'
dotnet $cli --runSession 'relocated.session.xml' --save 'D:\analysis\new-data\computed'
```
