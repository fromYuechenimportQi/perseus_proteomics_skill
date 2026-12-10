# Perseus 3.0.1.0 活动目录

目录覆盖该 Perseus 3.0.1.0 安装中 Matrix 与 Network 的 190 个注册活动。记录活动英文名、类别、子菜单标题、程序集类名和 XML 表示。菜单会随选中的矩阵以及插件可用性变化。目录中的 `category` 和 `heading` 来自软件注册的元数据，适合定位参数工厂。

| 范围 | 注册条目 | 参数来源 |
| --- | ---: | --- |
| Matrix / Processing | 128 | CLI 列表与运行时登记一致。全部取得序列化的参数树。 [activity-defaults.xml](activity-defaults.xml) |
| Matrix / Load、Analysis、Multi-proc.、Export | 33 | 按各类活动的参数工厂取得。 [activity-registry.json](activity-registry.json) |
| Network 各活动区 | 29 | 按网络和关联矩阵的参数工厂取得。 [activity-registry.json](activity-registry.json) |

Matrix Processing 的 128 个参数树中，31 个保存空矩阵的结果，97 个采用带分组和注释的合成矩阵。其余两行合计 62 个条目，其中 56 个取得参数树，另外 6 个的参数依赖本次未调用的外部环境。见 [其他活动的 XML 表示](activity-families.md)。该目录记录参数工厂输出和节点类型，活动执行情况以各参考中的实测为准。

## 查询与复制参数

在技能目录用 PowerShell 运行：

```powershell
python -B scripts/activity_catalog.py
python -B scripts/activity_catalog.py 'Imputation' --tab Matrix
python -B scripts/activity_catalog.py 'Log2 Transform' --tab Matrix --section Processing
python -B scripts/activity_catalog.py --parameters 'Transform' --tab Matrix --section Processing
python -B scripts/activity_catalog.py --parameters 'Replace missing values from normal distribution' --tab Matrix --section Processing
python -B scripts/activity_catalog.py --parameters 'Generic matrix export' --tab Matrix --section Export
```

先按活动名、菜单关键字或常用别名查询。`Log2 Transform` 对应 `Transform`，公式由 `Transformation` 参数指定。用返回的注册原名调用 `--parameters`，取出 `Parameters` 子树。活动同名时，用 `--tab` 和 `--section` 确定注册类型。标有 `context-required` 或采用合成输入的 XML 可能带 `ExampleSample*`、组别、注释字段或路径等示例内容。按真实上游节点重建选择和索引。若参数中出现 `{PERSEUS_BIN}`，用共享安装路径对应的 `$perseusBin` 替换。遇到没有参数树的记录，查看该条目的 `diagnostic` 或参考说明。[安装与共享路径说明](../../perseus-proteomics-router/references/installation.md)

把取出的参数树接入 [会话图](session-format.md) 时，使用记录里的准确 `name` 和 `kind`，保留 `Type` 以及所选分支。数据相关的选项以活动实际读取的矩阵为准。注意：

- 载入节点引用原始输入表的位置。下游活动通常使用上游表达列、数值注释列或分类选项各自的索引空间。
- 多输入、额外输出、网络转换及附在数据节点上的分析使用不同的连接与保存结构。根据 [活动类型参考](activity-families.md) 选择写法。
- `additionalTables` 等字段是注册声明。分支、过滤模式和插件依赖可能影响运行时输出。用已知结果的小矩阵验证参数与输出端口。

## Imputation 对照

本机操作界面的 **Data handling → Imputation** 子菜单显示正态分布和常数填补。用软件内的 **Search** 搜索 `Imputation`，可看到这两项与 `Replace imputed values by NaN`、`ImputeLCMD` 共四项，与注册表一致。前三项已用命令行运行。第四项在本机发现参数时报告缺少 PerseusR，保留已取得的参数树。[实测与完整 XML](imputation.md)
