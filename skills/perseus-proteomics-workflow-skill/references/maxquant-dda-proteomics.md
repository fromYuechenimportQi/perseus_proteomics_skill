# MaxQuant（DDA）蛋白质组学会话

用实际的 MaxQuant `proteinGroups.txt` 配置会话副本。[会话 XML](../assets/workflows/MaxQuant_proteomics.session.xml)

| 步骤 | 会话设置 |
| --- | --- |
| 导入与质控 | 以 `LFQ intensity` 列作为表达列，保留 `Protein IDs`、`Majority protein IDs` 等注释。依次删除 `Only identified by site`、`Reverse` 和 `Contaminant` 中标记 `+` 的行。 |
| 分组与转换 | `Categorical annotation rows → Create` 在会话内指定 `Grouping1`，按实验设计绑定样本的表达列与组别。对选中的表达列执行 `log2(x)`。 |
| 缺失值填补与质控 | 逐列进行正态分布填补，`Width=0.3`、`Down shift=1.8`。在填补后的 `matrix8` 上计算 PCA，关闭类别富集。 |
| 差异检验 | 比较 `grp1`（右组）与 `grp2`（左组），做双侧非配对 Student t 检验，`S0=0.1`，置换 FDR 为 5%，随机化设置 250 次。检验内要求总计至少 1 个有效值，报告 q 值及 `−log10(p)`。`matrix11` 是带统计量的主矩阵，`matrix12` 是检验汇总。 |

复用时在会话副本中按实际表头更新载入路径和索引。核对质控列名称与 `+` 标记、用于计算的 LFQ 列，以及样本组和比较方向。分组键使用完整表达列名。[会话格式](../../perseus-activities-skill/references/session-format.md)
