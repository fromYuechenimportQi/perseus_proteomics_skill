---
name: perseus-phosphoproteomics-workflow-skill
description: 复用磷酸化蛋白质组学会话，支持 MaxQuant DDA 位点表和 Spectronaut DIA 位点定量报告，用于样本质控、差异分析及查看各模板的输入要求。依赖于Perseus 3.0.1。
---

# Perseus 磷酸化蛋白质组学工作流

进入技能时读取 [manifest.yaml](manifest.yaml)，并按 `always_load` 的顺序读取相对清单路径列出的 Markdown 文件。

## 支持的输入格式

- MaxQuant（DDA）`Phospho (STY)Sites.txt` 位点表，含样本强度列及位点注释。
- Spectronaut（DIA）磷酸化位点定量报告（TSV），以 `PTM.Quantity` 列作为样本表达列，保留 `PTM.SiteProbability` 等位点注释。
- 对于**其他格式**，先检查表头和数据内容，识别候选磷酸化位点丰度矩阵、位点标识列和样本丰度列。将识别结果交给用户确认后，再继续分析。

## 建议分析流程

1. 读取磷酸化位点丰度表。MaxQuant 表包含多个磷酸化多重性的表达列时，用 `Expand site table` 展开位点表。
2. 对 MaxQuant 做质控，剔除 `Potential contaminant` 或 `Reverse` 标记为 `+` 的行。
3. 用 `Add annotation` 按含 UniProt accession 的字段添加注释。例如 MaxQuant 的 `Proteins` 或 Spectronaut 的 `PG.UniProtIds`。按搜库物种选择注释源。[UniProt 注释技能](../perseus-uniprot-annotation/SKILL.md)
4. 对线性尺度的位点丰度执行 `log2(x)` 转换。
5. 识别样本分组。优先查看实验设计或样本分组表，必要时根据样本列名推断。列出每组的样本及重复数，标明归属不确定的样本。涉及差异分析时，一并列出拟比较的组和比较方向。请用户确认后再继续分析。
6. 筛选有效值（可选，建议启用）。保留在至少一个组中有效值比例达到 70% 的位点记录。
7. 对缺失值执行逐列正态分布补值。
8. 按指定的组别和比较方向做差异分析。

## 运行会话

1. 按定量软件和采集方式从[模板目录](references/workflow-templates.md)选择会话。阅读该流程的输入、活动和依赖说明，再将模板复制到项目的工作目录。
2. 在会话副本中把 `PATH_TO_INPUT` 下的占位文件路径改为实际位点表的绝对路径，并更新会话中的表头和列索引。按上述分组步骤请用户确认，并按流程说明核对辅助依赖。
3. 使用共享配置提供的 `$cli`，执行 `dotnet $cli --runSession <会话副本.session.xml> --save <结果基名>`。按所选模板核对结果矩阵、检验汇总和附加分析。

需要查活动参数或改写会话结构时，使用 [Perseus 活动与会话 XML 技能](../perseus-activities-skill/SKILL.md)。

## 报告撰写

完成分析并核对产出后，向用户汇报以下信息。

1. **文件路径**。提供实际运行的 `.session.xml`、结果文件和已保存的中间文件的绝对路径链接，并注明用途。若生成了 `.sps` 或计算后会话 XML，一并列出。
2. **在 Perseus 中复现**。指导用户通过 **File → Open session** 打开 `.session.xml`，选中输入矩阵的载入节点，在 **Edit parameters** 中核对路径，然后单击 **Calculate** 复算。提示保留原始输入和辅助文件，并附上当前 Perseus 安装目录中 `New_features_in_Perseus3.pdf` 的链接（第 7–8 页）。
3. **实际分析参数**。依据本次运行的会话和日志，按步骤汇报实际设置。列明每组样本及重复数、筛选阈值、补值方法与参数（如逐列模式、`Width` 和 `Down shift`）、差异检验及比较方向、`S0`、FDR 校正方法与阈值，以及适用时的置换次数。标明跳过的步骤和未启用的设置。
