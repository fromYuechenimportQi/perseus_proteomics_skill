# DIA-NN（DIA）蛋白质组学

用实际的 DIA-NN 蛋白组丰度矩阵配置会话副本。两组差异检验生成主结果矩阵和比较汇总。[会话 XML](../assets/workflows/DIANN_test.session.xml)

| 步骤 | 会话参数 |
| --- | --- |
| 导入与转换 | `Generic matrix upload` 将 `Protein.Group` 等标识列导入为文本注释，将样本强度导入为表达列。对表达列取 `log2(x)`。 |
| 添加分组 | `Categorical annotation rows` 创建 `Grouping1`，按实验设计绑定完整表达列名和组别。 |
| 添加蛋白注释 | `Add annotation` 用 `Protein.Group` 匹配 UniProt accession。按搜库 FASTA 对应物种选择来源，并核对 `Gene name`、GO 或 KEGG 等所需字段。 |
| 补值 | 逐列做正态分布补值，`Width=0.3`、`Down shift=1.8`。 |
| 差异分析 | 双侧非配对 Student t 检验，差值方向为 `grp1 − grp2`，`S0=0.1`，置换 FDR 5%，随机化设置 250 次，报告 q 值和 `−log10(p)`。 |

注释后检查输出的命中率。[注释下载与匹配子技能](../../perseus-uniprot-annotation/SKILL.md)

换输入或安装目录时，在会话副本里重建导入路径与列索引、分组名称和比较方向。重新取得目标安装的注释来源和字段选择，`Source` 的数字索引随本机注释目录内容而变化。[会话格式](../../perseus-activities-skill/references/session-format.md)
