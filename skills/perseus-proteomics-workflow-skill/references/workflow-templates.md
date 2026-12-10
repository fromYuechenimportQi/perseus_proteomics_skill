# 蛋白质组学 XML 工作流模板

根据输入数据的分析层级和来源选择条目。总蛋白质组模板面向蛋白组层级的定量结果。磷酸化蛋白质组模板按实际工作流记录定量单位，例如磷酸化肽段或位点。

| 分析类型 | 定量软件与采集模式 | 适用场景 | XML 文件 |
| --- | --- | --- | --- |
| 蛋白质组学 | MaxQuant（DDA） | 从 `proteinGroups.txt` 导入 LFQ 丰度，完成质控、分组、Log2 转换、补值、PCA 和两组检验。[流程说明](maxquant-dda-proteomics.md) | [会话 XML](../assets/workflows/MaxQuant_proteomics.session.xml) |
| 蛋白质组学 | DIA-NN（DIA） | 从蛋白组定量矩阵导入样本，按 `Protein.Group` 加注释，完成分组、补值和两组检验。[流程说明](diann-proteomics.md) | [会话 XML](../assets/workflows/DIANN_test.session.xml) |
| 磷酸化蛋白质组学 | MaxQuant（DDA） | 从 `Phospho (STY)Sites.txt` 展开磷酸化位点，完成样本质控、两组差异检验和显著记录聚类。[磷酸化蛋白质组学工作流技能](../../perseus-phosphoproteomics-workflow-skill/SKILL.md) | [会话 XML](../../perseus-phosphoproteomics-workflow-skill/assets/workflows/MaxQuantDDA_test.session.xml) |
| 磷酸化蛋白质组学 | Spectronaut（DIA） | 分析 Spectronaut 位点报告，完成修饰筛选、样本质控和差异检验。[流程说明](../../perseus-phosphoproteomics-workflow-skill/references/spectronaut-dia-phosphoproteomics.md) | [会话 XML](../../perseus-phosphoproteomics-workflow-skill/assets/workflows/Spectronaut_DIA_phospho.session.xml) |

只需对 MaxQuant 蛋白丰度做 Log2 转换，或按实际表头和样本表生成会话时，见[MaxQuant 会话生成说明](../../perseus-activities-skill/references/maxquant-dda-proteomics.md)。

收到 XML 后，为对应条目补记所需输入文件及关键列、活动顺序、用户需要修改的参数和输出内容。如果原会话包含定位筛选、缺失值处理、归一化、差异检验或蛋白丰度校正，记录它实际使用的参数和输入。根据根元素确认文件类型和 CLI 入口，见 [会话与模板格式](../../perseus-activities-skill/references/session-format.md)。
