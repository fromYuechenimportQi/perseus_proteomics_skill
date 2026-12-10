---
name: perseus-customize-workflow
description: 收录和总结用户提供的一份或多份 Perseus .session.xml，在仓库中维护自定义会话库。用于导入自定义工作流、查询已有会话和按用户选择查看或复用会话。依赖于Perseus 3.0.1。
---

# Perseus 自定义工作流

进入技能时读取 [manifest.yaml](manifest.yaml)，并按 `always_load` 的顺序读取相对清单路径列出的 Markdown 文件。

## 如何提供会话 XML

1. 打开 Perseus 3.0.1，导入并分析自己的数据。
2. 完成分析后，选择 **File → Save session as**，保存会话。
3. 在保存目录中找到与 `.sps` 同名的 `.session.xml`。例如，保存为 `my-analysis.sps` 后，在同一目录查找 `my-analysis.session.xml`。
4. 将 `.session.xml` 提供给 Agent。要收录多个工作流，可以一次上传多份 `.session.xml`。

## 导入

使用[共享路径说明](../perseus-proteomics-router/references/installation.md)中定位的 `$skillsDir` 运行 `workflow_library.py import`，一次传入用户提供的一份或多份 `.session.xml`。

```powershell
$libraryTool = Join-Path $skillsDir 'perseus-customize-workflow/scripts/workflow_library.py'
python -B $libraryTool import 'D:\analysis\first.session.xml' 'D:\analysis\second.session.xml'
```

每个会话在技能目录的 `assets/workflows/<会话 ID>/` 中保存原名的 XML 和 `summary.md`。摘要记录输入、活动连接、分析与输出、可识别的参数和文件依赖。收录时以 XML 中的配置为依据描述流程和预期输出。重复导入同名且内容相同的 XML 会返回已有的会话 ID。同名且内容不同的会话会分配新的 ID。多个文件中如有格式错误，向用户逐项报告收录结果。

会话库位于当前使用的技能目录内，并由 `.gitignore` 忽略，适合保存可能包含样本名和本机路径的用户会话。

## 列出与选择

用户询问「我有哪些自定义会话」时，从磁盘读取最新列表。

```powershell
$libraryTool = Join-Path $skillsDir 'perseus-customize-workflow/scripts/workflow_library.py'
python -B $libraryTool list
```

读取列表中各会话的 `summary.md`，向用户列出文件名、会话 ID 和主要分析步骤，附上 XML 与摘要链接，让用户选择。用户已明确指定会话时，按文件名或 ID 定位，同名的候选项用 ID 区分。用户选定后，提供对应的 XML 和摘要。收到运行请求时，为所选会话创建工作副本，按实际数据核对输入路径、列绑定、分组和辅助依赖。会话结构和命令行入口见[会话 XML 格式](../perseus-activities-skill/references/session-format.md)。

## 报告撰写

实际运行自定义会话并核对产出后，向用户汇报以下信息。

1. **文件路径**。提供实际运行的 `.session.xml`、结果文件和已保存的中间文件的绝对路径链接，并注明用途。若生成了 `.sps` 或计算后会话 XML，一并列出。
2. **在 Perseus 中复现**。指导用户通过 **File → Open session** 打开 `.session.xml`，选中输入矩阵的载入节点，在 **Edit parameters** 中核对路径，然后单击 **Calculate** 复算。提示保留原始输入和辅助文件，并附上当前 Perseus 安装目录中 `New_features_in_Perseus3.pdf` 的链接（第 7–8 页）。
3. **实际分析参数**。依据本次运行的会话和日志，按步骤汇报实际设置。列明每组样本及重复数、筛选阈值、补值方法与参数（如逐列模式、`Width` 和 `Down shift`）、差异检验及比较方向、`S0`、FDR 校正方法与阈值，以及适用时的置换次数。标明跳过的步骤和未启用的设置。
