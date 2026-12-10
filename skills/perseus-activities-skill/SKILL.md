---
name: perseus-activities-skill
description: 查找 Perseus 的矩阵与网络活动、注册名称和 XML 参数，并用 PerseusCmd 编写和验证 .session.xml。用于查询活动或执行蛋白质组学操作，例如 MaxQuant 蛋白丰度 Log2 Transform、缺失值处理、分组与差异分析。依赖于Perseus 3.0.1。
---

# Perseus 活动与会话 XML

进入技能时读取 [manifest.yaml](manifest.yaml)，并按 `always_load` 的顺序读取相对清单路径列出的 Markdown 文件。

## 查找与运行活动

1. 根据所需操作在[活动目录](references/activity-catalog.md)中运行 `scripts/activity_catalog.py`。按名称、菜单或别名搜索，再用 `--parameters` 和注册原名取出参数 XML。用 `--tab`、`--section` 区分同名活动。需要解释活动含义或补查参数时，查阅[活动发现与扩展](references/activities.md)。
2. 编写 XML 时，从输入表头确认标识列、表达列、注释和数据尺度。按[会话 XML 格式](references/session-format.md)指定输入路径、列角色和连接，复用 `scripts/session_xml.py` 的单矩阵构建方法。载入索引用原 TSV 的列位置，后续活动的选项与索引以实际到达该节点的矩阵为准。分析、多输入和网络节点的结构见[活动类型](references/activity-families.md)。
3. 需要执行分析时，使用 `dotnet $cli --runSession <workflow.session.xml> --save <computed>`。该版本从 XML 的载入节点取文件路径。需要定量矩阵时，把导出节点接在目标矩阵上。确认 CLI 日志和退出码，并核对实际导出的列、行与数值。向用户提供矩阵和对应的 `.session.xml`。

在 Windows 上使用共享配置提供的 `$cli` 运行 PerseusCmd。当前安装的命令参数可用 `dotnet $cli --help` 核对。[安装与共享路径说明](../perseus-proteomics-router/references/installation.md)

## 常用工作流

- MaxQuant DDA `proteinGroups.txt` 的 Log2 转换及 LFQ 分析见[工作流说明](references/maxquant-dda-proteomics.md)。只要求 Log2 时，用 `--keep-flagged --export` 生成载入、转换与导出流程。
- 复用 MaxQuant DDA 或 DIA-NN DIA 的蛋白组会话时，使用[蛋白质组学工作流技能](../perseus-proteomics-workflow-skill/SKILL.md)。复用 MaxQuant DDA 或 Spectronaut DIA 磷酸化位点会话时，使用[磷酸化蛋白质组学工作流技能](../perseus-phosphoproteomics-workflow-skill/SKILL.md)。
- 需要用 `Add annotation` 按 UniProt accession 添加基因名或 GO 时，使用已安装的 `perseus-uniprot-annotation` 技能获取对应物种的注释表，配置来源并核对匹配覆盖率。
- 需要追溯注册范围、程序集和版本限制时，查看[证据记录](references/evidence.md)。

## 报告撰写

通过本技能实际执行分析并核对产出后，向用户汇报以下信息。

1. **文件路径**。提供实际运行的 `.session.xml`、结果文件和已保存的中间文件的绝对路径链接，并注明用途。若生成了 `.sps` 或计算后会话 XML，一并列出。
2. **在 Perseus 中复现**。指导用户通过 **File → Open session** 打开 `.session.xml`，选中输入矩阵的载入节点，在 **Edit parameters** 中核对路径，然后单击 **Calculate** 复算。提示保留原始输入和辅助文件，并附上当前 Perseus 安装目录中 `New_features_in_Perseus3.pdf` 的链接（第 7–8 页）。
3. **实际分析参数**。依据本次运行的会话和日志，按步骤汇报实际设置。列明每组样本及重复数、筛选阈值、补值方法与参数（如逐列模式、`Width` 和 `Down shift`）、差异检验及比较方向、`S0`、FDR 校正方法与阈值，以及适用时的置换次数。标明跳过的步骤和未启用的设置。
