# 发现和扩展 Perseus 活动

## 处理预设之外的需求

1. 根据用户的分析目的搜索本机目录，定位注册名称、节点类型和参数结构。按菜单浏览时，可参考界面指南中的载入、处理、分析、多输入处理和导出区段。[本机活动目录](activity-catalog.md) · [Cox Lab 界面指南](https://cox-labs.github.io/coxdocs/perseus_user_intereface.html)
2. 需要了解矩阵类型、参数含义及输出时，打开该活动的说明。遇到菜单名称或默认值差异，以目标安装版本的参数和运行结果为准。[Cox Lab 活动索引](https://cox-labs.github.io/coxdocs/perseus_activities.html)
3. 缺少参数样本时，可按下面的 CLI 方法提取单矩阵处理活动的参数，或从同版本保存的会话中读取。
4. 用用户的表头和分组填写数据相关参数。按实际输出连接节点或附加分析，并用小矩阵验证新增活动的计算和输出，再用于用户的完整会话。[会话 XML 格式](session-format.md) · [其他活动类型的写法](activity-families.md)

## 从已安装的插件取得参数

优先复用 `scripts/protein_groups.py` 与 `scripts/grouped_analysis.py` 中已通过会话执行验证的参数。新增活动时，从当前安装的 CLI 取得准确活动名和默认值。下面用一个最小 `Template` 文档让 Perseus 本身调用插件参数工厂。元素名按程序使用的拼写写为 `ActivitesXml`。

```powershell
dotnet $cli --listActivities --filter Normalization
$template = Join-Path $run 'activity-probe.template.xml'
'<Template><Name/><Description/><ActivitesXml/><Edges/><LegendColors/><LegendTexts/></Template>' |
  Set-Content -Encoding utf8 -LiteralPath $template
dotnet $cli --addStep $template 'Scale to interval'
dotnet $cli --showTemplate $template --verbose
```

从 `ActivitesXml/WorkflowNodeXml/Parameters` 提取整个参数子树，保留标签、`Name` 和 `Type`。已验证把 `--addStep` 生成的 `MqApi.Param` 类型用于会话，并修改 `Scale to interval` 的参数：

```python
import xml.etree.ElementTree as ET

# session 是 Session() 实例，matrix 是刚接出的矩阵节点位置。
params = ET.parse(probe_template).find("./ActivitesXml/WorkflowNodeXml/Parameters")
params.find(".//*[@Name='Matrix access']/Value").text = "1"  # Columns
params.find(".//*[@Name='Minimum']/Value").text = "-2"
params.find(".//*[@Name='Maximum']/Value").text = "2"
matrix, = session.process(matrix, "Scale to interval", params)
```

该活动把每列映射到区间 \([-2, 2]\)。已验证 `[5, 10, 25]` 变成 `[-2, -1, 2]`，`[100, 175, 200]` 变成 `[-2, 1, 2]`。用于按列减中位数的活动是 `Subtract`，选择 `Matrix access=1`（Columns）和 `Subtract what=1`（Median）。

`--addStep` 以空矩阵生成参数。选择依赖实际数据的列、组、分类值时，选项可能为空。用上游矩阵填入选项和索引，并检查所选分支的参数。必要时查同版本内置 `test/test1.session.xml` 或可用的同版本会话。活动也可能额外产出表格，接边前核对其端口。

## 已核对的蛋白质组学活动

| 活动名 | 参数要点 |
| --- | --- |
| `Transform` | `Transformation` 是公式字符串，`Columns` 是表达列多选。LFQ 的 `log2(x)` 把 0 转为缺失值 `NaN`。 |
| `Filter rows based on categorical column` | `Column` 是带 `Values` 子参数的单选。对标准 MaxQuant 标记选中 `+`，`Mode=0` 删除匹配行，`Filter mode=0` 缩小矩阵。这个活动要求该类别在到达本节点的矩阵中存在。生成器先按顺序统计各标记仍可删除的行，零匹配的节点会省去。 |
| `Categorical annotation rows` | `Action=0` 为 Create，其中 `Row name` 命名注释行，`Values` 为完整表达列名到组名的字典。两组比较用组在表达列顺序中首次出现的次序填写选项。 |
| `Filter rows based on valid values` | `Min. valids=0` 取计数分支。对 `Mode`，`0` 为总计，`1` 为每组均达标，`2` 为任一组达标。模式 1、2 指向上游 `Grouping`。 |
| `Replace missing values from normal distribution` | 随包会话记录 `Width=0.3`、`Down shift=1.8`、`Mode=1`（按列）和 `Columns`。这些是随包会话的一组设定。明确需要填补时再设置列与参数，并确定它在筛选和检验之前或之后的位置。 |
| `Two-sample tests` | `Grouping` 下的 `First group (right)` 减去 `Second group (left)` 得到 Difference。`Test=0` 为 Student，`Test=1` 为 Welch。双侧 `Side=0`，BH 校正 `Use for truncation=1`。完整分支写法见 `two_sample_tests`。未达到检验有效值阈值的行可能保留在主矩阵，其 p/q 是 `NaN`；解读差值时用 p 值有限的行。 |
| `Generic matrix export` | 会话用 `ExportNode`，`File name` 指向 TSV。`Export with annotations=true` 包含 `#!{Type}` 等元数据行。`Write quality and imputed matrices=false` 只写指定矩阵。 |

## 核对运行

用预期结果明确的小矩阵测试新增活动。核对 CLI 退出码、标准输出中的报错、写出的会话与 TSV，以及保留行数和数值。至少检验方向、缺失值处理、选中的样本及新统计列。表达列取 log2 后，组均值差可解释为 log2 尺度的倍数变化。

单独使用线性模板时，可运行 `dotnet $cli --load input.txt --applyTemplate edit.template.xml --save output.txt`。这条路线自动推断起始矩阵的列类型，并可能在跳过不适用活动之后返回 0。应检查 `Skipped step` 等日志以及输出列。需要明确载入列类型、可复算的输入路径、分支或导出节点时用会话。
