---
name: perseus-proteomics-workflow-skill
description: 查找和复用总蛋白质组工作流，包括 MaxQuant DDA 和 DIA-NN DIA 会话。用于按蛋白组层级的输入选择、改写或运行 .session.xml。依赖于Perseus 3.0.1。
---

# Perseus 蛋白质组学工作流

进入技能时读取 [manifest.yaml](manifest.yaml)，并按 `always_load` 的顺序读取相对清单路径列出的 Markdown 文件。

## 支持的输入格式

- MaxQuant（DDA）`proteinGroups.txt`，以 `LFQ intensity` 等蛋白丰度列作为样本表达列。
- DIA-NN（DIA）蛋白组丰度矩阵（TSV），以 `Protein.Group` 标识蛋白组，其余表达列按表头选择。
- 对于**其他格式**，先检查表头和数据内容，识别候选蛋白组丰度矩阵、蛋白组标识列和样本丰度列。将识别结果交给用户确认后，再继续分析。

## 建议分析流程

1. 读取 MaxQuant 或 DIA-NN 的蛋白丰度表，确认蛋白组标识列和样本表达列。
2. 对 MaxQuant 做质控，剔除 `Reverse`、`Potential contaminant`（部分导出为 `Contaminant`）或 `Only identified by site` 标记为 `+` 的行。
3. 用 `Add annotation` 按含 UniProt accession 的字段添加注释。例如 MaxQuant 的 `Majority protein IDs`、`Protein IDs`，或 DIA-NN 的 `Protein.Group`。按搜库物种选择注释源。[UniProt 注释技能](../perseus-uniprot-annotation/SKILL.md)
4. 对线性尺度的丰度执行 `log2(x)` 转换。
5. 识别样本分组。优先查看实验设计或样本分组表，必要时根据样本列名推断。列出每组的样本及重复数，标明归属不确定的样本。涉及差异分析时，一并列出拟比较的组和比较方向。请用户确认后再继续分析。
6. 筛选有效值（可选，建议启用）。保留在至少一个组中有效值比例达到 70% 的蛋白组。
7. 对缺失值执行逐列正态分布补值。
8. 按指定的组别和比较方向做差异分析。

## 运行会话

1. 按定量软件、采集方式和定量层级从[工作流目录](references/workflow-templates.md)选择会话，再查看该模板的流程、参数和输入要求。
2. 将模板复制到工作目录。把 `PATH_TO_INPUT` 下的占位文件路径改为实际丰度表的绝对路径，并更新会话中的表头和列索引。按上述分组步骤请用户确认。若使用 `Add annotation`，还需核对本机注释来源与字段选择。
3. 使用共享配置提供的 `$cli`，执行 `dotnet $cli --runSession <会话副本.session.xml> --save <结果基名>`。核对 CLI 日志、结果矩阵及分析输出。需要交付 TSV 时，把导出节点接到指定结果矩阵上。

需要查询活动、修改会话结构或按输入生成新会话时，使用 [Perseus 活动与会话 XML 技能](../perseus-activities-skill/SKILL.md)。
