# 矩阵和网络活动的会话节点

[活动索引](activity-registry.json) 补充单矩阵 Processing 目录，记录 Matrix 的 33 个其他活动和 Network 的 29 个活动。范围是 Perseus 3.0.1.0 当前安装包里按 v3 GUI 规则注册的两个标签页。下表中的数目按 `tab + section` 统计。

| 区段 | Matrix | Network | XML 位置或 `TypeName` |
| --- | ---: | ---: | --- |
| Load | 9 | 4 | `LoadNode` |
| Processing | 单矩阵目录另列 128 项 | 14 | `ProcessingNode` |
| From matrix | 0 | 2 | `FromMatrixNode` |
| To matrix | 0 | 3 | `ToMatrixNode` |
| Merge with matrix | 0 | 2 | `MergeWithMatrixNode` |
| Analysis | 15 | 2 | `DataNode/Analyses/AnalysisInfoXml` |
| Multi-proc. | 8 | 1 | `MultiProcessingNode` |
| Export | 1 | 1 | `ExportNode` |

## 从菜单找到 XML 参数

GUI 加载 `Plugin*.dll` 和 `PerseusPlugin*.dll`，用 `IsActive` 筛选，再按 `IMatrixActivity` 或 `INetworkActivity` 分标签页。每页按活动接口划分区段。Processing 有 `category` 时，菜单层级为 `category → heading → name`。其他带标题的活动按 `heading → name` 排列。无标题时，带标题的区段把活动收在 `Misc.`。工具栏按钮还取决于 `HasButton` 和图标，菜单项与工具栏快捷按钮可以同时存在。XML 的 `Name` 填索引中的 `name` 原文。

每条索引记录包含实现程序集 `assembly`、实现类型 `type` 和参数工厂方法 `factory`。对 56 个活动，`parameters_xml` 是实际工厂返回并由 .NET XML 序列化的 `Parameters` 片段，状态为 `default-parameters`。它仍须接入完整会话图，按实际输入填入列角色、分类、索引、文件和其它字段。索引的 `context` 记录参数工厂调用时的输入。

- `no-input` 用于载入类工厂。
- `empty` 使用空矩阵或空网络，多个输入时按 `min_inputs` 构造。空的 `Values` 要依上游结果填写。
- `synthetic` 表示空输入无法获取参数后，换用三行四列表达数据、分类行、文本列、数值列，或含两节点一条边且有注释列的小网络。选项中的 `Control`、`Treatment`、`Example network` 等词来自这些合成对象。

六个 `external-not-probed` 项的参数工厂使用脚本互操作插件，可检查 R/Python 及其包。请在指定运行环境中取同版本并保存的参数。工厂结果只表明参数可序列化，每项的无界面运行及产物需要各自验证。

## 怎样接到图上

- `LoadNode` 从原始文件或其它起始数据生成矩阵或网络，`ExportNode` 从一个数据节点接入文件导出。通用矩阵载入、导出的已运行写法见 [会话格式](session-format.md)。
- 普通 `ProcessingNode` 单输入。节点的 `DataType` 用活动所在的数据类型，Matrix 为 0，Network 为 3。
- `FromMatrixNode` 用矩阵作为输入、产生所在标签页的数据类型。`ToMatrixNode` 使用所在标签页的数据类型为输入、产生矩阵。在这两个转换节点上，`DataType` 都使用插件所属标签页的值。
- `MergeWithMatrixNode` 的输入端口 0 接主数据，端口 1 接矩阵，分别对应 `DataInId` 和 `MatrixInId`。`MultiProcessingNode` 按端口顺序接多份输入，生成 `DataInIds/int` 列表，输入数量见索引的 `min_inputs` 与 `max_inputs`。
- 编辑多输入或跨类型 XML 时，按 [会话格式](session-format.md) 同步 `Edges`、两组端点列表、`NodesInputEdges` 和 `NodesOutputEdges`。参考同版本的保存样本确定 `WorkflowEdgeXml/DataType` 和每个输出端口。程序重载时从输入边重建 ID。静态检查发现同版本 GUI 的 Merge 和 Multi-proc. 建图方法对输入边写的是 Matrix（0），其中网络节点本身仍是 Network（3）。

已用手写的 `MultiProcessingNode` 重算 `Matching columns by name`。该活动的参数为 `<Parameters />`，两条边的 `ToInputIndex` 依次取 0 和 1。输入两张矩阵分别含 `A, B` 和 `B, C`，导出确认按 `B, A, C` 排列，共享列 B 对齐，两边各自缺少的值写为 `NaN`。

另用两条人工边实测了 `From matrix → To matrix`。从 TSV 载入 `source`、`target` 文本列，设置 `Network is directed=true`，再用 `Table=2`（Edges）把网络边转换回矩阵。PerseusCmd 导出的两条边与输入的端点、方向一致。设置为 `false` 时，同一例子导出每条无向边的两个方向。

## Analysis 示例

把分析附在现有 `DataNode` 上。在 `WorkflowNodeXml` 内加入下列子树，`Type` 用分析类型的数值。这个例子使用矩阵的两个表达列。

```xml
<Analyses>
  <AnalysisInfoXml>
    <Name>Histogram</Name>
    <Type>0</Type>
    <Parameters>
      <ParameterGroup Name="" CollapsedDefault="false">
        <MultiChoiceParam Type="MqApi.Param.MultiChoiceParam, MqApi, Version=1.0.0.0, Culture=neutral, PublicKeyToken=null" Name="Columns" Repeats="false">
          <Value><Item>0</Item><Item>1</Item></Value>
          <Values><Item>Expression A</Item><Item>Expression B</Item></Values>
        </MultiChoiceParam>
      </ParameterGroup>
    </Parameters>
  </AnalysisInfoXml>
</Analyses>
```

用三行双表达列的模拟 TSV 测试过上述写法。PerseusCmd 读取参数、算出直方图并将 `HistogramResult` 保存在结果 `.sps`，回读会话确认结果注册在数据节点 1。若需要独立图文件，还需核实该分析的导出机制。

## 核对来源

注册与菜单规则来自 `PerseusLib.dll` 的 `PerseusLib.Forms.PerseusMainControl.InitMainControl`、`AddStandardActivities`、`AddActivitiesWithHeading`、`AddActivity`，以及 `Utils.dll` 的 `PluginUtils.GetPlugins`。REA 托管方法检查证据为 `ev_3ebc7a3195a4541fa90f046118035eb559ceb5d8851982624cea28c701ff7cf4`。节点保存和输入重建取自 `PerseusLibS.Workflow.PerseusWorkflowModel.WorkflowExport`、`WorkflowImport`、`RebuildRuntimeLinkage` 和相应 `Add*` 方法。[程序集证据](evidence.md)
