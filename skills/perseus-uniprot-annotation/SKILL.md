---
name: perseus-uniprot-annotation
description: 为 Perseus 的 Add annotation 查找、下载或准备蛋白注释文件。用于按 UniProt accession 给 DIA-NN Protein.Group 或 MaxQuant 蛋白标识补充 Gene name、基因座和 GO 注释，并核对物种、匹配率及会话 XML 的注释来源。依赖于Perseus 3.0.1。
---

# Perseus UniProt 注释

进入技能时读取 [manifest.yaml](manifest.yaml)，并按 `always_load` 的顺序读取相对清单路径列出的 Markdown 文件。

1. 从搜索 FASTA 或项目记录确定物种及 NCBI Taxonomy ID。核对待匹配列的命名空间。DIA-NN 示例用 `Protein.Group` 文本列，组内多个 UniProt accession 用分号分隔。保留原始标识，按蛋白组核对匹配覆盖率。
2. 优先检查共享路径 `$perseusBin` 下的 `conf/annotations`。缺少目标物种时，从 [MPIB PerseusAnnotations](https://datashare.biochem.mpg.de/s/qe1IqcKbz2j2Ruf) 选择该物种的 `mainAnnot.*.txt` 或 `mainAnnot.*.txt.gz`。需要自定义字段或共享目录缺少目标物种时，从 UniProtKB 下载 TSV 并转为 Perseus 注释表。[下载与转换](references/sources.md)
3. 在 Perseus 3.0.1.0 用 **Tools → Annotation download…** 查找下载入口。安装目录中的 `.txt` 或 `.txt.gz` 可在 **Add annotation → Source** 中选择。按需选 `Gene name`、GO 生物过程（BP）、分子功能（MF）、细胞组分（CC）的名称或 ID。将对应蛋白标识列选为 **UniProt column**。[Cox Lab 操作说明](https://cox-labs.github.io/coxdocs/addannotationtomatrix.html)
4. 在 XML 中更换注释文件或运行环境时，按当前安装的来源顺序重建 `Source` 的选择、选项和分支，再按文件表头重建 `Annotations to be added`。用一批已知 accession 核对输出的基因名和 GO，报告命中蛋白组数与总数。写法见 [XML 匹配要点](references/sources.md#在会话里选用注释文件)。
