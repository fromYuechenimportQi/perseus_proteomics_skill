# 缺失值填补

在本机 Perseus 3.0.1.0 的 **Matrix → Processing → Data handling → Imputation** 菜单，实见正态分布和常数填补。用 GUI 的 **Search** 搜索 `Imputation` 时，结果还包括把已填补值恢复为 `NaN` 和 `ImputeLCMD`。以下按活动列出 XML 和运行核验。

## 正态分布填补

Perseus 3.0.1.0 的矩阵菜单路径为 **Data handling → Imputation → Replace missing values from normal distribution**。它在会话中是 `ProcessingNode`，`Name` 与菜单中的完整英文名称相同，`DataType=0`。连一个输入矩阵和一个输出矩阵。参数窗口和随包会话中的四个参数一致。[Cox Lab 活动说明](https://cox-labs.github.io/coxdocs/replacemissingfromgaussian.html)

| XML 参数 `Name` | 默认值 | 含义 |
| --- | --- | --- |
| `Width` | `0.3` | 填补分布的标准差等于此值乘以观测值的样本标准差。 |
| `Down shift` | `1.8` | 填补分布的均值比观测均值低多少个观测标准差。 |
| `Mode` | `1` | `0` 为 `Total matrix`，合并所有选中列的有限值估计一次分布。 `1` 为 `Separately for each column`，分别估计各列分布。 |
| `Columns` | 全部主表达列 | `Value/Item` 指向上游矩阵的零基列位置。编号顺序为主表达列在前，数值注释列在后。`Values/Item` 同序记录列名。 |

### 会话参数 XML

以下上游矩阵有两列主表达数据 `LFQ intensity A` 和 `LFQ intensity B`，两列都选中。若只填补 B，保留两项 `Values`，把 `Value` 改为 `<Value><Item>1</Item></Value>`。在当前版本中，交换 `Values` 的列名不会改变 `Value` 所指的实际位置。更改上游列顺序时，应重建选择索引。

```xml
<Parameters>
  <ParameterGroup Name="" CollapsedDefault="false">
    <DoubleParamWf Type="BaseLibS.Param.DoubleParamWf, BaseLibS, Version=2.8.1.0, Culture=neutral, PublicKeyToken=null" Name="Width">
      <Value>0.3</Value>
    </DoubleParamWf>
    <DoubleParamWf Type="BaseLibS.Param.DoubleParamWf, BaseLibS, Version=2.8.1.0, Culture=neutral, PublicKeyToken=null" Name="Down shift">
      <Value>1.8</Value>
    </DoubleParamWf>
    <SingleChoiceParamWf Type="BaseLibS.Param.SingleChoiceParamWf, BaseLibS, Version=2.8.1.0, Culture=neutral, PublicKeyToken=null" Name="Mode">
      <Value>1</Value>
      <Values>
        <Item>Total matrix</Item>
        <Item>Separately for each column</Item>
      </Values>
    </SingleChoiceParamWf>
    <MultiChoiceParamWf Type="BaseLib.Param.MultiChoiceParamWf, BaseLib, Version=0.0.0.0, Culture=neutral, PublicKeyToken=null" Name="Columns" Repeats="false">
      <Value>
        <Item>0</Item>
        <Item>1</Item>
      </Value>
      <Values>
        <Item>LFQ intensity A</Item>
        <Item>LFQ intensity B</Item>
      </Values>
    </MultiChoiceParamWf>
  </ParameterGroup>
</Parameters>
```

把这段放入 [会话图](session-format.md) 的处理节点，或用 `scripts/imputation_xml.py` 生成参数。若用 CLI 的 `--addStep` 取得参数，空矩阵会产生空列选择。运行前要依据上游矩阵填入 `Columns`。

### 计算与验证

观测值的算术均值为 \(\mu\)，样本标准差为 \(s\)（分母 \(n-1\)）。程序对选定范围内的每个 `NaN` 或正负无穷从均值为 \(\mu-\text{Down shift}\cdot s\)、标准差为 \(\text{Width}\cdot s\) 的正态分布抽一次值。例如选一列，观测值为 `10、12、14` 时，\(\mu=12\)、\(s=2\)，默认参数给出均值 `8.4`、标准差 `0.6`。这一步保留有限观测值，包括数值 `0`。若上游 `log2(x)` 已把原始强度的零值转换为 `NaN`，这些位置会进入填补。

- 随机种子为 `7`，每次活动执行时重新初始化。逐列模式按选中列、再按行抽样。全矩阵模式按行、再按选中列抽样。相同输入和选取次序重复运行，两次实测导出一致。
- 主表达矩阵记录填补标记，并添加数值注释列 `Number Of Imputations`，按行统计主表达值的填补次数。选中的数值注释列也可被填补，其填补次数不会计入这一列。空选择时矩阵保持原状，且不新增计数列。
- 逐列模式下，选中的主表达列若少于两个有限观测值，该列会从结果中移除。同样情况下，选中的数值注释列保持原状。全矩阵模式下，所有选中单元格合计少于两个有限值时会返回错误。
- 在小型模拟矩阵上，默认参数跑了两次。包含两个缺失主表达值的行报告 `Number Of Imputations=2`，原本的零值保持为 `0`。把 `Width` 设为 `0` 后，上述 A 列缺失位实际导出 `8.3999996`，等于下移后的均值（浮点误差范围内）。同一矩阵选 A、B 一起池化时，两列的缺失位实际导出 `-45.764534`，等于两列有限值合并后算出的下移均值。

格式证据来自随包 `test/test1.session.xml` 和对 `PerseusPluginLib.dll` 的检查。REA Evidence `ev_5b7d45f6d71e58a76226df4cceccc2fb465cc2fdfdac187d017c5a2c90c2bc1b` 定位 `PerseusPluginLib.Impute.ReplaceMissingFromGaussian` 的 `GetParameters`（`0x06000525`）、逐列分支（`0x06000526–0x06000527`）和全矩阵分支（`0x06000529`）。均值及样本标准差分母来自 `MqApi.Num.ArrayUtils.MeanAndStddev`。上述导出行为已用手写的会话参数和本机 PerseusCmd 实测。

## 常数填补

会话节点的 `TypeName=ProcessingNode`、`Name=Replace missing values by constant`、`DataType=0`。节点有一个输入矩阵和一个输出矩阵。界面显示 `Value=0` 和 `Columns`，其中默认选择主表达列。下面的子树把 A 列的缺失值填为 `-99`。保留所有上游主表达列，再按需附上数值注释列作为 `Values`，`Value` 中只写所选位置。

```xml
<Parameters>
  <ParameterGroup Name="" CollapsedDefault="false">
    <DoubleParamWf Type="BaseLibS.Param.DoubleParamWf, BaseLibS, Version=2.8.1.0, Culture=neutral, PublicKeyToken=null" Name="Value">
      <Value>-99</Value>
    </DoubleParamWf>
    <MultiChoiceParamWf Type="BaseLib.Param.MultiChoiceParamWf, BaseLib, Version=0.0.0.0, Culture=neutral, PublicKeyToken=null" Name="Columns" Repeats="false">
      <Value><Item>0</Item></Value>
      <Values><Item>LFQ intensity A</Item><Item>LFQ intensity B</Item></Values>
    </MultiChoiceParamWf>
  </ParameterGroup>
</Parameters>
```

该活动对选定位置只替换 `NaN`。实测 A 列的空值变成 `-99`，A 列的数值 `0` 与 `Infinity` 保留，未选中的 B 列缺失值仍为 `NaN`。输出的 `Number Of Imputations` 按行计主表达值的填补次数。静态证据为 `PerseusPluginLib.Impute.ReplaceMissingByConstant` 的 `GetParameters`、`ProcessData` 和 `ReplaceMissingsByVal`。REA Evidence `ev_6aa5529e7d249d183c44e1a22349b9c84f6c7ec131342aba07abadcf80beb568`。

## 恢复已填补值为 NaN

会话节点的 `TypeName=ProcessingNode`、`Name=Replace imputed values by NaN`、`DataType=0`。参数工厂输出空参数组：

```xml
<Parameters>
  <ParameterGroup Name="" CollapsedDefault="false" />
</Parameters>
```

它依据上游矩阵保存的填补标记恢复主表达值。实测同一会话先填补再执行恢复活动，上游用正态分布填成 `12` 的单元格恢复为 `NaN`，该行另一列的原始观测值 `40` 保持。

## ImputeLCMD

会话节点的 `TypeName=ProcessingNode`、`Name=ImputeLCMD`、`DataType=0`。用 `python -B scripts/activity_catalog.py --parameters ImputeLCMD` 查看该安装的参数树，包含脚本文件、脚本文本、附加参数、可执行文件及预览导出设置。本机样本中脚本和可执行文件参数为空，参数发现报告缺少 PerseusR。执行所需的选项和结果仍需在配置相应 R 环境后验证。

## 接入 LFQ 会话

向 `scripts/protein_groups.py` 传 `--impute normal` 或 `--impute constant`，填补会接在表达转换和可选的有效值筛选之后、比较之前。默认生成流程省略这一步。用 `--impute-mode total` 切换全矩阵模式，用 `--impute-width`、`--impute-down-shift` 或 `--impute-value` 指定参数。要只选若干填补列，可用 `scripts/imputation_xml.py` 的 `normal_distribution(columns, selected, ...)` 或 `constant(columns, selected, ...)`。在提供的模拟表中，逐列模式设 `Width=0`、`Down shift=0` 后，`P_MISSING` 的 C2 缺失值填为该列观测均值 `4.5`；常数模式设 `Value=-99` 则填为 `-99`。
