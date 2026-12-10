---
name: perseus-proteomics-router
description: 介绍和选择本仓库的 Perseus Proteomics 技能，依赖于Perseus 3.0.1。用于回答「我能用 Perseus proteomics skill 做什么？」、选择技能、引导安装及保存共享软件路径。
---

# Perseus Proteomics 技能 Router

进入技能时读取 [manifest.yaml](manifest.yaml)，并按 `always_load` 的顺序读取相对清单路径列出的 Markdown 文件。

## 安装与共享路径

从官方页面下载 Perseus 3.0.1，完整解压，在 Windows 安装 .NET 8 Desktop Runtime，然后把包含 `bin/PerseusCmd.dll` 的目录提供给 Agent。Agent 验证版本后将路径保存到当前仓库的本地配置，供所有技能复用。[Perseus 官方下载](https://maxquant.org/download_asset/perseus/latest) · [安装与共享路径说明](references/installation.md)

## 如何路由

- 用户问「我能用 Perseus proteomics skill 做什么？」或询问项目有哪些能力时，用下表列出全部子技能，简要说明各自用途，并附上技能入口链接。
- 用户提出具体分析、注释或会话管理需求时，按分析层级、输入来源和目标选择子技能，阅读其 `SKILL.md` 及其中指定的依赖，再处理请求。用户点名某个子技能时，从该技能入口开始。
- 用户问「我有哪些自定义会话？」时，使用下表的自定义工作流技能查询当前仓库的会话库，并请用户选择所需会话。

## 可用子技能

| 需求 | 技能 | 能做什么 |
| --- | --- | --- |
| 总蛋白质组分析 | [perseus-proteomics-workflow-skill](../perseus-proteomics-workflow-skill/SKILL.md) | 处理 MaxQuant DDA `proteinGroups.txt` 和 DIA-NN 蛋白组丰度矩阵。按实验设计进行质控、分组、转换、补值和差异分析。 |
| 磷酸化位点分析 | [perseus-phosphoproteomics-workflow-skill](../perseus-phosphoproteomics-workflow-skill/SKILL.md) | 处理 MaxQuant DDA 位点表和 Spectronaut DIA 位点定量报告，复用位点筛选、分组、质控和差异检验会话。 |
| 查询或执行单个活动 | [perseus-activities-skill](../perseus-activities-skill/SKILL.md) | 查询活动名称和参数，编写并验证 Perseus 会话 XML，可用于 Log2 转换、有效值筛选、补值或 PCA。 |
| 蛋白注释 | [perseus-uniprot-annotation](../perseus-uniprot-annotation/SKILL.md) | 按物种和 UniProt accession 准备 `Add annotation` 所需文件，补充基因名、基因座和 GO，核对匹配率。 |
| 自定义会话管理 | [perseus-customize-workflow](../perseus-customize-workflow/SKILL.md) | 收录多份用户提供的 `.session.xml` 并生成摘要，列出本地已收录的会话，供用户选择查看或复用。 |
