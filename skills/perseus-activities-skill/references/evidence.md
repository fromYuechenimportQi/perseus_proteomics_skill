# Perseus 3.0.1.0 格式证据

证据来自 Windows 版 Perseus 3.0.1.0 随包手册、示例 XML 和程序集。下面的程序集令牌仅对应本次检查的构建。REA CLI 7.0.0 核对托管元数据和 CIL 调用，ILSpy 9.1 用于阅读关键方法的反编译控制流。

## 随包文件

| 安装目录中的相对路径 | 观察到的内容 | SHA-256 |
| --- | --- | --- |
| `New_features_in_Perseus3.pdf` | 第 7–9 页说明 XML session 的保存、重算及模板用途。第 10 页给出 .NET 8 命令行入口。 | `1900569085519eba4165c50b14bce5146599ad5c68348ba55e6d525df3d9a904` |
| `test/test1.session.xml` | `WorkflowDataXml` 根元素、上传节点的八行参数、多节点连线和统计插件参数实例。 | `545a07802267cac48f9a82e565ba83717b7c8d81f319fb21358f759785a5f90e` |
| `test/session1.template.xml` | `Template` 根元素，活动列表元素拼作 `ActivitesXml`。示例活动保存名称和布局。 | `494dd46ba2716387dbd7ccb94748479220cce049134871300c08e77a8dbfdf8d` |

## 静态证据

| 程序集与 REA Evidence ID | 方法与结论 |
| --- | --- |
| `PerseusCmd.dll` · `ev_f1a7bfe562562371780fb193150c4d41ab7fdecadf91088e4531e69cd1a47d38` | 托管程序集版本 `3.0.1.0`，目标框架 `.NETCoreApp,Version=v8.0`。 |
| `PerseusLibS.dll` · `ev_c504a64aad14829abb73e1886040d7022a726e9ccfeaeb6880c07b74bbb40af8` | `RunCommandLine.Dispatch` (`0x06000054`) 优先进入 `--runSession` 分支。`HandleRunSession` (`0x0600005b`) 按 XML 中的加载参数运行，`--save` 指定输出会话的共同基名。`ChangeFolderXml` (`0x0600005f`) 保留原文件名，改写加载参数第一行及文件参数的目录，文件参数也可指向导出。 |
| 同上 · `Workflow.PerseusWorkflowModel` | `WorkflowImport` (`0x06000167`) 用 `XmlSerializer` 读入 `WorkflowDataXml`，由节点、边和索引数组恢复关系。`RebuildRuntimeLinkage` (`0x06000169`) 按 `DataNode` 的出现顺序重新分配 ID，并从输入边恢复活动的输入。`WorkflowExport` (`0x06000166`) 将数据仓库的 ID 和类型写入 `Keys` 与 `Values`。 |
| `PerseusPluginLib.dll` · `ev_d1a915d1b2c35be4693cc469b476347ff2a41082281c6a5ad20d04e5668fc3ed` | `GenericMatrixUpload.LoadData` (`0x06000444`) 从 `File` 读取路径与列索引，同时读取 `Limit rows`。`TabSeparatedExport.GetParameters` (`0x060005ca`) 定义 `File name` 与两个布尔参数。`TabSeparatedExport.Export` (`0x060005c9`) 根据 `Export with annotations` 选择相应的文本写出方法。 |
| `MqApi.dll` · `ev_506626de3d169b9785c1e7030f2d90ddf935c6632c10105776ef9fea3523e18d` | `ParameterGroup.ReadXml` (`0x06000393`) 用 `Type` 属性解析参数类，并按该类反序列化。`PerseusLoadMatrixParam.ReadXml` (`0x060003e5`) 依次读入 `Value`、`MainFilterParameters`、`NumericalFilterParameters`。 |

若需在另一份安装上复查，先读取该环境的 `$cli` 和 `$perseusBin`，再使用 REA CLI。`--type` 可重复，输出证据文件路径须为新路径。[安装与共享路径说明](../../perseus-proteomics-router/references/installation.md)

```powershell
rea inspect-managed-artifact $cli --json
rea inspect-managed-members (Join-Path $perseusBin 'PerseusLibS.dll') `
  --type 'PerseusLibS.RunCommandLine' `
  --type 'PerseusLibS.Workflow.PerseusWorkflowModel' `
  --detail summary --evidence_output '.\workflow.rea.json' --json
```

## 命令行核验

在 Windows 上运行一份手写的 `LoadNode → DataNode → ExportNode` 会话。输入是含三个蛋白、一个 LFQ 列和一个分类列的模拟 TSV。XML 里省略了 `Keys` 和 `Values`，并为 `Id` 与 `DataInId` 填入无关数字。命令同时传入了一个不存在的 `--load` 路径。

退出码为 `0`，生成 `.sps`、`.session.xml` 和独立导出文件。导出保留三个蛋白、表达值 `32`、`64`、`128` 及 `#!{Type}` 注释行。这个实验核实了随包手册第 10 页示例在该构建上的实际行为，`--runSession` 从 XML 里的路径加载。

用技能脚本从零生成会话，并在本机构建通过两组核验：

- 随技能提供的七行模拟表，排除三类 MaxQuant 标记后再做每组至少三次有效观测的筛选，保留两个蛋白。Welch 检验的 p 值与 SciPy 在相对误差 `1e-8` 内一致，效应方向及 Benjamini–Hochberg q 值与独立计算一致。
- 随包的 `test/selected_proteinGroups_1.txt`，共 4972 行。通过三个质控列筛选后导出 4793 行，导出 ID 的顺序和独立用 TSV 读取筛选的结果一致。

命令行核验覆盖当前 Windows 构建。对新增活动或其他版本，用已知结果的小矩阵核实其参数和输出。
