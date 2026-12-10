# MaxQuant DDA 蛋白组定量

读取 `proteinGroups.txt` 的表头，确认定量类型和数据尺度。`scripts/protein_groups.py` 默认选择 `LFQ intensity ` 开头的样本列，并保留 `Majority protein IDs`，缺失时用 `Protein IDs`。用户指定原始 `Intensity`、其他定量列或样本子集时，重复传入 `--sample "完整列名"` 以显式选择并排序。`--id-column` 可切换蛋白标识列。MaxQuant 各类定量列见 [Cox Lab 输出表说明](https://cox-labs.github.io/coxdocs/output_tables.html)。

## 仅做 Log2 转换

蛋白丰度未指定定量类型且输入包含 LFQ 时，采用 `LFQ intensity` 样本列，并在交付时说明。对线性丰度使用 `Transform`，将 `Transformation` 设为 `log2(x)`，并按导入后的表达列顺序设置 `Columns`。Perseus 对正值取以 2 为底的对数，MaxQuant 用作未定量标记的零值在导出中写为 `NaN`。官方示例也使用 LFQ 表达列和 `log2(x)`。[Cox Lab LFQ 示例](https://cox-labs.github.io/coxdocs/interactions.html#transformation)

单步转换用 `--keep-flagged` 保留输入蛋白组，`--export` 把转换后的矩阵写成 TSV。会话活动依次是 `Generic matrix upload`、`Transform`、`Generic matrix export`。已在 Log2 尺度的输入可用 `--already-log2` 跳过转换。

按共享路径说明读取 `$skillsDir` 和 `$cli`，将 `$source` 设为实际丰度表路径。[安装与共享路径说明](../../perseus-proteomics-router/references/installation.md)

```powershell
$skill = Join-Path $skillsDir 'perseus-activities-skill'
$source = 'D:\analysis\proteinGroups.txt'
$run = New-Item -ItemType Directory -Path (Join-Path $env:TEMP ('perseus-log2-' + [guid]::NewGuid().ToString('N')))
$xml = Join-Path $run.FullName 'maxquant-log2.session.xml'
$tsv = Join-Path $run.FullName 'maxquant-log2.tsv'
python -B "$skill/scripts/activity_catalog.py" 'Log2 Transform' --tab Matrix --section Processing
if ($LASTEXITCODE -ne 0) { throw 'Activity lookup failed' }
python -B "$skill/scripts/protein_groups.py" $source $xml --keep-flagged --export $tsv
if ($LASTEXITCODE -ne 0) { throw 'Session generation failed' }
dotnet $cli --runSession $xml --save (Join-Path $run.FullName 'computed')
if ($LASTEXITCODE -ne 0 -or -not (Test-Path -LiteralPath $tsv -PathType Leaf)) { throw 'Perseus export failed' }
```

核对导出的蛋白 ID、样本列顺序和表达值，抽查正值的 `log2(x)` 以及零值对应的 `NaN`。读取数据行时跳过 Perseus 的 `#!{Type}` 注释行。交付 `maxquant-log2.tsv` 与包含输入、转换和导出路径的 `maxquant-log2.session.xml`。复算时保留 XML 的输入路径，或按[会话 XML 格式](session-format.md)改写路径。

## 分组、筛选与比较

生成器默认利用已有的标准质控列 `Only identified by site`、`Reverse`、`Potential contaminant` 剔除相应的 `+` 行。它根据输入中的实际标记创建过滤节点，换数据时重新生成会话。

- 用 `--groups` 传两列表头为 `column<TAB>group` 的 TSV，覆盖所选的每个样本。按需要设置 `--min-valid` 和作用范围 `--valid-mode total|each-group|any-group`。
- 用户指定填补时，用 `--impute normal|constant` 在缺失值筛选之后、检验之前加相应活动。配置见[缺失值填补](imputation.md)。
- 两组比较用 `--compare 处理组 对照组`，组别来自样本表。默认双侧非配对 Welch t 检验、Benjamini–Hochberg FDR 0.05，差值为处理组均值减对照组均值。选择等方差检验时用 `--test student`。两组都至少有两个样本列，每行至少各有两个有效观测才纳入检验。

设好上例中的 `$skill` 和 `$cli` 后，可用随附的小型数据运行分组示例。

```powershell
$run = New-Item -ItemType Directory -Path (Join-Path $env:TEMP ('perseus-demo-' + [guid]::NewGuid().ToString('N')))
$xml = Join-Path $run.FullName 'workflow.session.xml'
python -B "$skill/scripts/protein_groups.py" "$skill/assets/demo-proteinGroups.txt" $xml `
  --groups "$skill/assets/demo-groups.tsv" --min-valid 3 --valid-mode each-group `
  --compare Treatment Control --export (Join-Path $run.FullName 'results.tsv')
if ($LASTEXITCODE -ne 0) { throw 'Session generation failed' }
dotnet $cli --runSession $xml --save (Join-Path $run.FullName 'computed')
if ($LASTEXITCODE -ne 0) { throw 'Perseus session failed' }
```

结果应保留 `P_EFFECT`、`P_EQUAL` 两个蛋白。前者差值约 4.666667、p 值约 0.015902、q 值约 0.031804，后者差值为 0。对真实数据核对表达列、分组顺序、保留行数和检验列。Perseus 导出的 `#!{Type}` 和 `#!{C:Group}` 是元数据行。
