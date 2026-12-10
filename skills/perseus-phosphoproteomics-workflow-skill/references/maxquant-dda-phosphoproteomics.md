# MaxQuant（DDA）磷酸化蛋白质组学

用实际的 MaxQuant `Phospho (STY)Sites.txt` 配置会话副本。会话展开位点表、执行两组差异检验，再对显著记录生成聚类热图。[会话 XML](../assets/workflows/MaxQuantDDA_test.session.xml)

## 输入与计算顺序

| 步骤 | 会话设置 |
| --- | --- |
| 1. 导入位点表 | `Generic matrix upload` 读取 MaxQuant 位点表，选取各样本 `Intensity <样本>___1/___2/___3` 主表达列。数值注释包括 `Localization prob`、`PEP` 和 `Position`，分类注释包括 `Potential contaminant`、`Reverse`，文本注释包括蛋白标识和位点序列。 |
| 2. 展开位点表 | `Expand site table` 将三种磷酸化多重性对应的强度列叠成行，每个样本保留一列表达值。结果新增 `Multiplicity` 与 `Unique identifier`。 |
| 3. 质控与转换 | 依次删除 `Potential contaminant=+` 和 `Reverse=+` 的行，再对样本强度取 `log2(x)`。`Localization prob` 仅作为数值注释保留。 |
| 4. 分组与有效值筛选 | 用 `Categorical annotation rows → Create from experiment name` 生成 `Grouping`，从样本名末尾识别重复编号。保留在至少一个组中有效值比例达到 70% 的记录。 |
| 5. 补值与样本质控 | 逐列进行正态分布填补，`Width=0.3`、`Down shift=1.8`。在填补后的 `matrix11` 上附加直方图和 PCA。直方图选择表达列，PCA 关闭类别富集。 |
| 6. 两组差异检验 | 按指定的右组和左组做双侧、非配对 Student t 检验。`S0=0.1`，置换 FDR 为 5%，随机化设置为 250 次。检验内有效值筛选设为总计至少 1 个有效值、最低比例 0%。报告 q 值、`−log10(p)`、检验统计量和 `Difference`，差值为右组均值减左组均值。 |
| 7. 选择显著记录 | 在主输出 `matrix13` 保留对应比较的显著标记 `+`，再选择两组的表达列，同时保留位点注释和统计列。另一输出 `matrix14` 是该次比较的汇总。 |
| 8. 标准化与聚类热图 | 对显著矩阵按行做 Z-score，使用均值与标准差。在 `matrix17` 上对行和列分别做层次聚类，使用欧氏距离和平均连接。k-means 预处理参数为 300 簇、最多 10 次迭代、1 次重启。该版本仅对对象数超过 300 的维度应用这项预处理。 |

## 复用前核对

在 XML 副本中检查 `Generic matrix upload` 节点下 `PerseusLoadMatrixParamWf/Value` 的第一行。输入移到其他目录或改名时，把这一行改为实际文件路径。若表头顺序或列名有变化，按新表头重建载入列索引，再核对转换、填补、直方图和热图的选列，以及样本命名能否生成预期分组和比较。[会话格式与路径](../../perseus-activities-skill/references/session-format.md)
