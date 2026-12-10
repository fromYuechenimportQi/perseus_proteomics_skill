# Spectronaut（DIA）磷酸化蛋白质组学

用实际的 Spectronaut 磷酸化位点报告配置会话副本，根据样本名核对配对的位点概率列和定量列。[会话 XML](../assets/workflows/Spectronaut_DIA_phospho.session.xml)

| 步骤 | 会话设置 |
| --- | --- |
| 导入与修饰筛选 | 将 `PTM.Quantity` 列作为表达列，将 `PTM.SiteProbability` 和 `PTM.SiteLocation` 列作为数值注释。按 `PTM.ModificationTitle` 保留 `Phospho (STY)` 记录。 |
| 分组与转换 | `Categorical annotation rows → Create` 用完整表达列名显式指定 `Grouping1`。`Transform` 对表达列执行 `log2(x)`。 |
| 添加注释 | `Add annotation` 用 `PG.UniProtIds` 匹配 UniProt accession，按搜库物种选择注释源和字段。 |
| 有效值筛选与填补 | 每行在至少一个组中达到 70% 的有效值时保留。对保留的表达矩阵逐列进行正态分布填补，`Width=0.3`、`Down shift=1.8`。 |
| 样本质控 | 在 `matrix7` 上附加 PCA 和直方图。PCA 计算 5 个主成分并关闭类别富集，直方图选择表达列。 |
| 差异分析 | `Two-sample tests` 按指定的组对做双侧非配对 Student t 检验，`S0=0.1`，置换 FDR 为 5%，随机化 250 次。报告 q 值和 `−log10(p)`，差值为右组均值减左组均值。`matrix8` 是主结果，`matrix9` 是检验汇总。 |

复用时按实际表头重建表达列和注释列索引，并用完整表达列名填写分组字典。核对样本分组和各比较的左右组。当前会话的注释文件来自本机 Perseus 注释目录，`Source` 索引随安装而异。换安装或数据物种时，按实际 FASTA 和表内 accession 选择注释来源，再检查匹配率。[UniProt 注释技能](../../perseus-uniprot-annotation/SKILL.md) · [会话格式](../../perseus-activities-skill/references/session-format.md)
