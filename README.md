# perseus_proteomics_skill

Perseus 是一款用于质谱蛋白质组学数据下游分析的软件，支持数据归一化、统计检验和可视化。[Perseus 软件介绍](https://cox-labs.github.io/coxdocs/perseus_instructions.html)

本项目提供一套 Agent 技能，帮助蛋白质组学研究人员构建工作流，并调用 Perseus 3.0 执行分析。

[交给 Agent 安装](#agent-install) · [English](README_EN.md)

## 项目理念

这个项目旨在帮助科研工作者用自然语言描述蛋白质组学分析需求。提供定量矩阵、样本分组和分析条件后，Agent 可以将这些要求转成 Perseus 工作流，记录每一步使用的参数，便于复查和复用。

## 实现方式

Perseus 从 3.0.1 版起提供命令行工具 `PerseusCmd`。对 MaxQuant、DIA-NN、Spectronaut 等质谱搜库与定量软件的导出结果，Agent 根据数据表头、样本分组和分析要求编写 `.session.xml`，在其中指定输入文件、列角色、分析步骤及参数，再通过命令行交给 Perseus 计算。

Perseus 3.0 随包手册以 MaxQuant 的 `proteinGroups.txt` 为例。

```sh
dotnet Perseus/bin/PerseusCmd.dll --load proteinGroups.txt --runSession dataset1.session.xml
```

在实测的 Perseus 3.0.1.0 中，`--runSession` 以会话 XML 的载入节点为准。换数据时，更新 XML 中的输入路径，并核对列映射。[会话 XML 格式](skills/perseus-activities-skill/references/session-format.md)

## 快速开始

提供定量矩阵。涉及按组筛选或组间比较时，同时提供样本分组，并说明哪一组是对照组。

| 想做什么 | 直接这样说 |
| --- | --- |
| 补值 | 帮我根据正态分布补值。 |
| 数据有效化（筛选有效值） | 请保留至少一个组中有效值比例达到 70% 的蛋白。 |
| 差异分析 | 设置 `S0=0.1`，对所有处理组分别与对照组进行差异分析。 |
| 画图 | 请对样本做一个 PCA，并绘制 PC1–PC2 散点图。 |
| 运行差异分析 Pipeline | 请完成差异分析 Pipeline。 |

**差异分析 Pipeline** 依次对 `LFQ intensity` 列进行 Log2 转换、按有效值筛选蛋白、填补缺失值，并执行基于 `S0` 的双样本 t 检验。

## 项目依赖

本仓库的 Perseus 工作流已在 Windows 上验证。

| 依赖 | 版本和用途 | 下载 |
| --- | --- | --- |
| Perseus 3.0 | 使用 `3.0.1.0`，完整解压后通过 `bin/PerseusCmd.dll` 运行分析。 | [Perseus 下载](https://maxquant.org/download_asset/perseus/latest) |
| Python | `3.9` 或更新版本。仓库安装器和辅助脚本使用 Python 标准库。 | [Python 下载](https://www.python.org/downloads/) |
| .NET | `PerseusCmd` 需要 .NET 8 Runtime。Windows 版 .NET 8 Desktop Runtime 包含命令行所需的运行时，也支持 Perseus 图形界面。 | [Microsoft .NET 8 下载](https://dotnet.microsoft.com/zh-cn/download/dotnet/8.0) |
| Git | 通过 `git clone` 获取仓库时使用。 | [Git 下载](https://git-scm.com/downloads) |
| Node.js 和 npm | 用于 `npx` 手动安装。`skills@1.10.1` 要求 Node.js `22.20.0` 或更新版本。 | [Node.js 下载](https://nodejs.org/en/download) |

## 安装

`skills/` 下每个含 `SKILL.md` 的目录都是一个技能。本项目的 Router、分析工作流和注释技能互有引用，建议将六个技能安装在同一目录下，保留各自的说明、清单、脚本和会话模板。

### Agent Install

把下面对应的一整句复制给 Codex、Claude Code 或 WorkBuddy，即可让有本地终端权限的 Agent 安装整套 Perseus Proteomics 技能。

1. **Codex 安装** `请帮我安装 https://github.com/fromYuechenimportQi/perseus_proteomics_skill#codex-install`
2. **Claude Code 安装** `请帮我安装 https://github.com/fromYuechenimportQi/perseus_proteomics_skill#claude-code-install`
3. **WorkBuddy 安装** `请帮我安装 https://github.com/fromYuechenimportQi/perseus_proteomics_skill#workbuddy-install`

Agent 打开对应链接后，按该客户端的安装参数执行以下步骤。

1. 定位当前项目或工作区，复用本机已有的完整仓库副本，或将仓库克隆到本地。
2. 从目标项目根目录运行仓库安装器。可以用 `scripts/install_skills.py` 的绝对路径跨目录调用，随后以相同目标参数加 `--check` 校验六个技能。
3. 用安装后的 [路径工具](skills/perseus-proteomics-router/references/installation.md) 检查 Perseus 3.0.1。优先使用已登记的安装目录，或把来源仓库中已验证的目录登记到安装副本。用户提供 Perseus 压缩包时，Agent 可以解压后登记。Windows 缺少 .NET 8 Desktop Runtime 时，可用 `winget install --exact --id Microsoft.DotNet.DesktopRuntime.8` 补齐依赖，并再次验证 `PerseusCmd` 版本。[Microsoft .NET 安装说明](https://learn.microsoft.com/dotnet/core/install/windows?tabs=netcore31#install-with-windows-package-manager-winget)
4. 首次获取 Perseus 压缩包时，由用户在官方下载页填写资料并确认许可。Agent 收到下载的压缩包或解压目录后继续配置和验证。遇到客户端文件权限或系统安装授权时，请用户完成对应授权步骤。[Perseus 官方下载](https://maxquant.org/download_asset/perseus/latest)

更新时先拉取仓库的新版本，再用相同参数重新运行安装器和 `--check`。安装器同步完整技能目录并校验内容，每个安装位置的自定义会话和 Perseus 路径配置独立保存在本地。

### Codex Install

在目标项目根目录用 Python 3.9 或更新版本运行安装器。项目安装写入 `.agents/skills/`。需要跨项目使用时，加上 `--global`，校验时使用相同参数。以下命令以本仓库为目标项目。[仓库安装器](scripts/install_skills.py) · [Codex 技能目录](https://learn.chatgpt.com/docs/build-skills#where-codex-loads-local-skills)

```powershell
python -B scripts/install_skills.py --list
python -B scripts/install_skills.py --agent codex
python -B scripts/install_skills.py --agent codex --check
```

### Claude Code Install

使用 `--agent claude-code` 安装到目标项目的 `.claude/skills/`。需要跨项目使用时，加上 `--global`，校验时使用相同参数。[Claude Code 技能目录](https://code.claude.com/docs/en/skills#where-skills-live)

```powershell
python -B scripts/install_skills.py --agent claude-code
python -B scripts/install_skills.py --agent claude-code --check
```

### WorkBuddy Install

在 WorkBuddy 本地工作区中，用 `--dest` 指向当前版本识别的技能目录。以下以工作区的 `.agents/skills/` 为例。完成校验后，在 WorkBuddy 的「技能 → 已安装」中核对六个技能。[WorkBuddy 技能目录说明](https://developer.cloud.tencent.com/techpedia/2610/20530) · [WorkBuddy 技能管理](https://cloud.tencent.com/document/product/1831/134432)

```powershell
python -B scripts/install_skills.py --dest .agents/skills
python -B scripts/install_skills.py --dest .agents/skills --check
```

### npx Install

手动安装时，在目标项目根目录打开 PowerShell。用 `node --version` 确认 Node.js 为 22.20.0 或更新版本，然后运行下列命令，从 GitHub 安装并列出全部六个技能。使用本地的干净仓库副本时，把 `$source` 换成该副本的绝对路径。[skills CLI 命令说明](https://github.com/vercel-labs/skills/blob/main/docs/commands.md)

```powershell
$source = 'https://github.com/fromYuechenimportQi/perseus_proteomics_skill'
npx --yes skills@1.10.1 add $source --agent codex --skill '*' --yes --copy
npx --yes skills@1.10.1 list --agent codex
```

Claude Code 用户将两处 `--agent codex` 改为 `--agent claude-code`。WorkBuddy 工作区支持 `.agents/skills/` 时，可沿用示例中的参数。需要跨项目使用时，在两条命令中均加入 `--global`。确认清单列出六个技能后，继续配置 Perseus。更新已有的安装且需要保留个人会话或本机配置时，使用仓库安装器。

### Chatbox 和其他 Agent

Chatbox 桌面版可从工作模式读取 `~/.agents/skills/` 或 `~/.claude/skills/`。也可以在 Chatbox 中打开本地技能文件夹，再用 `--dest` 将整套技能安装到该文件夹。运行会话时，在工作模式中启用代码执行并选择实际工作目录。[Chatbox 工作模式配置](https://chatboxai.app/en/guide/work-mode/configuration)

```powershell
python -B scripts/install_skills.py --dest 'D:\path\to\agent\skills'
python -B scripts/install_skills.py --dest 'D:\path\to\agent\skills' --check
```

其他支持本地 `SKILL.md` 的 Agent 可用同样方式安装到各自的技能目录。

### 配置 Perseus 并开始使用

下载 Perseus 3.0.1，完整解压并安装 .NET 8 Desktop Runtime。将包含 `bin/PerseusCmd.dll` 的目录发给 Agent，在使用的那套技能中登记路径。[安装与共享路径说明](skills/perseus-proteomics-router/references/installation.md)

开启新会话后，可以问「我能用 Perseus proteomics skill 做什么？」来查看功能，或直接说明输入格式和分析目标。

## 技能索引

问 Agent「我能用 Perseus proteomics skill 做什么？」即可查看全部技能及适用场景。[perseus-proteomics-router](skills/perseus-proteomics-router/SKILL.md)

| 技能 | 用途 |
| --- | --- |
| [perseus-uniprot-annotation](skills/perseus-uniprot-annotation/SKILL.md) | 按 UniProt accession 准备注释文件，为蛋白补充基因名和 GO 注释。 |
| [perseus-activities-skill](skills/perseus-activities-skill/SKILL.md) | 查询 Perseus 活动及其参数，编写并验证会话 XML。 |
| [perseus-proteomics-workflow-skill](skills/perseus-proteomics-workflow-skill/SKILL.md) | 复用 MaxQuant DDA 和 DIA-NN DIA 总蛋白质组工作流。 |
| [perseus-phosphoproteomics-workflow-skill](skills/perseus-phosphoproteomics-workflow-skill/SKILL.md) | 复用 MaxQuant DDA 和 Spectronaut DIA 磷酸化位点工作流。 |
| [perseus-customize-workflow](skills/perseus-customize-workflow/SKILL.md) | 在本地收录并总结多个自定义会话，列出已收录的工作流供用户选择。 |
