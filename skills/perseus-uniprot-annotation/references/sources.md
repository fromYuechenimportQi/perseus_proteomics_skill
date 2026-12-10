# Perseus 蛋白注释来源与格式

## 优先使用 Perseus 注释库

Perseus 的 **Tools → Annotation download…** 指向 Cox Lab 的注释共享。可直接打开机构 HTTPS 页面，在 `PerseusAnnotation/Current/FrequentlyUsed` 或 `Current/OrganismSpecific` 按科学名寻找与搜索 FASTA 对应的 `mainAnnot` 文件。本次核对的当前目录使用 `.txt`，如 `mainAnnot.homo_sapiens.txt`、`mainAnnot.mus_musculus.txt` 和 `mainAnnot.arabidopsis_thaliana.txt`。已有同物种的文件可直接使用，`.txt.gz` 可保留压缩格式。[常用物种下载目录](https://datashare.biochem.mpg.de/s/qe1IqcKbz2j2Ruf?path=%2FPerseusAnnotation%2FCurrent%2FFrequentlyUsed) · [Cox Lab 下载步骤](https://cox-labs.github.io/coxdocs/modifications.html#add-annotation)

两份已核对的直接下载链接按物种选择。[拟南芥](https://datashare.biochem.mpg.de/s/qe1IqcKbz2j2Ruf/download?path=%2FPerseusAnnotation%2FCurrent%2FFrequentlyUsed&files=mainAnnot.arabidopsis_thaliana.txt) · [酿酒酵母 S288C](https://datashare.biochem.mpg.de/s/qe1IqcKbz2j2Ruf/download?path=%2FPerseusAnnotation%2FCurrent%2FFrequentlyUsed&files=mainAnnot.saccharomyces_cerevisiae_%28strain_atcc_204508___s288c%29.txt)

保存到执行 Perseus 的安装目录下的 `bin/conf/annotations`，再打开 **Add annotation** 检查 `Source`。已有同名文件时，用有版本或日期的文件名保存下载的副本。保留来源、物种、文件名、下载日期和校验值，便于复算时找到同一版本。

## 从 UniProtKB 下载并转换

在 UniProtKB 按物种或搜索 FASTA 对应的 proteome ID 查询。可以在搜索结果页下载 TSV 并选择所需字段。用 **Entry** 匹配 accession，**Gene Names (primary)** 提供推荐基因名，**Gene Names (ordered locus)** 提供基因座名称。GO 可以选择 BP、MF、CC 三类及 GO ID。各字段可能缺值，按实际注释保留空单元格。[UniProt 官方下载说明](https://www.uniprot.org/help/downloads) · [基因名字段说明](https://www.uniprot.org/help/gene_name)

下面用拟南芥（Taxonomy ID 3702）演示公开物种级下载。在本技能目录运行，换物种时修改 `$taxon`。请求仅包含物种和字段，不需要提交实验表。

```powershell
$taxon = '3702'
$fields = 'accession,gene_primary,gene_oln,go_p,go_f,go_c,go_id'
$tsv = "uniprot_$taxon.tsv"
$annotation = "mainAnnot.uniprot_$taxon.txt"
if ((Test-Path -LiteralPath $tsv) -or (Test-Path -LiteralPath $annotation)) {
  throw 'Choose fresh download and annotation paths.'
}
$url = "https://rest.uniprot.org/uniprotkb/stream?query=organism_id%3A${taxon}&format=tsv&fields=${fields}"
curl.exe --fail --show-error --location --output $tsv $url
if ($LASTEXITCODE -ne 0) { throw 'UniProt download failed.' }
python -B scripts/uniprot_to_perseus.py $tsv $annotation
if ($LASTEXITCODE -ne 0) { throw 'Perseus annotation conversion failed.' }
```

转换后的表用第一列 `UniProt` 匹配 accession。第二行以 `#!{Type}` 开始，后面为字段声明 `Text` 或 `Categorical`。`Gene name` 和 `Ordered locus` 分列保存。三类 GO 名称列保留原有的 `[GO:…]` 标识，`GO IDs` 单独保存合并后的 GO ID。已用公开的拟南芥 UniProtKB 小样本测试转换，并用 Perseus 3.0.1.0 的注释读取器核对映射。

GO Consortium 也提供按物种的 UniProt ID 版 GAF，用于需要 GO 证据等字段的任务。GAF 有自己的字段布局，转换后才能交给 Perseus 的 **Add annotation**。[UniProtKB API](https://www.uniprot.org/api-documentation/uniprotkb) · [GO 注释下载](https://geneontology.org/docs/download-go-annotations/)

## 在会话里选用注释文件

- `Add annotation` 是 `ProcessingNode`。对 UniProt 注释，在活动的匹配列选择 `UniProt column`，用导入的文本列，例如 DIA-NN 的 `Protein.Group`。Perseus 3.0.1.0 按分号拆分组成员，匹配后把文本或分类注释合并去重，蛋白组仍保留一行。带 isoform 后缀的 accession 优先匹配完整 ID，找不到时才尝试去掉后缀。
- 会话的 `Source/Value` 保存的是**序号**。其 `Values/Item` 和 `SubParams/Parameters` 按本机可用来源对齐。同一分支里的 `UniProt column` 使用文本列索引，`Annotations to be added` 使用注释列索引。目录内容或表头变化时，重新取得目标安装的活动参数并按名称设定选择。使用 `--changeFolder` 迁移会话后也要单独核对该来源和序号。
- 查看输出中 `Gene name` 和各 GO 字段的非空行数。一个含多个 accession 的蛋白组按一行计数。覆盖率低时，先核对搜索 FASTA 的物种、accession 版本及标识格式，再在实际输入上尝试合适的注释表。
