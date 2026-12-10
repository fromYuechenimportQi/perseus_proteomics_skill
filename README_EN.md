# perseus_proteomics_skill

Perseus is software for downstream analysis of mass spectrometry-based proteomics data, with tools for normalization, statistical testing, and visualization. [Introduction to Perseus](https://cox-labs.github.io/coxdocs/perseus_instructions.html)

This project provides a set of agent skills that help proteomics researchers build workflows and run them with Perseus 3.0.

[Install with an agent](#agent-install) · [简体中文](README.md)

## Project overview

This project lets researchers describe proteomics analyses in natural language. Provide a quantitative matrix, sample groups, and analysis settings. The agent uses them to build a Perseus workflow and records the parameters for each step so you can review and reuse it.

## How it works

Perseus has included the `PerseusCmd` command-line tool since version 3.0.1. For exports from mass spectrometry search and quantification tools such as MaxQuant, DIA-NN, and Spectronaut, the agent uses the table headers, sample groups, and analysis requirements to write a `.session.xml` file. The session specifies input files, column roles, analysis steps, and parameters. The agent then runs it through Perseus on the command line.

The manual included with Perseus 3.0 uses MaxQuant's `proteinGroups.txt` as an example.

```sh
dotnet Perseus/bin/PerseusCmd.dll --load proteinGroups.txt --runSession dataset1.session.xml
```

In testing with Perseus 3.0.1.0, `--runSession` loaded the input specified by the load node in the session XML. When switching datasets, update the input paths in the XML and check the column mappings. [Session XML format](skills/perseus-activities-skill/references/session-format.md)

## Quick start

Provide a quantitative matrix. For group-based filtering or comparisons between groups, include the sample group assignments and identify the control group.

| Task | Example prompt |
| --- | --- |
| Missing-value imputation | Impute missing values from a normal distribution. |
| Filter by valid values | Keep proteins with at least 70% valid values in at least one group. |
| Differential analysis | Set `S0=0.1` and run a differential analysis comparing each treatment group with the control group. |
| Plotting | Run PCA on the samples and plot PC1 against PC2. |
| Run the differential analysis pipeline | Run the differential analysis pipeline. |

The **differential analysis pipeline** applies a log2 transformation to the `LFQ intensity` columns, filters proteins by valid values, imputes missing values, and runs a two-sample t-test with the `S0` parameter.

## Installation

Each directory under `skills/` that contains a `SKILL.md` is a skill. The router, workflows, and annotation skill reference one another. Install all six skills under the same parent directory so their instructions, manifests, scripts, and session templates stay together.

### Agent Install

Copy the full prompt for your client into Codex, Claude Code, or WorkBuddy. An agent with local terminal access can install the complete Perseus Proteomics skill set.

1. **Codex** `Please install https://github.com/fromYuechenimportQi/perseus_proteomics_skill/blob/main/README_EN.md#codex-install`
2. **Claude Code** `Please install https://github.com/fromYuechenimportQi/perseus_proteomics_skill/blob/main/README_EN.md#claude-code-install`
3. **WorkBuddy** `Please install https://github.com/fromYuechenimportQi/perseus_proteomics_skill/blob/main/README_EN.md#workbuddy-install`

The agent opens the link and follows the installation steps for its client.

1. Locate the current project or workspace. Reuse a complete local copy of this repository or clone it.
2. Run the repository installer from the target project's root. You can call `scripts/install_skills.py` by its absolute path from a different directory. Run it again with the same destination arguments and add `--check` to verify all six skills.
3. Use the path tool in the installed skill set to check for Perseus 3.0.1. Reuse a registered path or register a path verified in the source repository. If the user provides a Perseus archive, extract it and register the resulting directory. On Windows, if .NET 8 Desktop Runtime is missing, run `winget install --exact --id Microsoft.DotNet.DesktopRuntime.8` and check the `PerseusCmd` version again. [Perseus path setup](skills/perseus-proteomics-router/references/installation.md) · [Microsoft .NET installation guide](https://learn.microsoft.com/dotnet/core/install/windows?tabs=netcore31#install-with-windows-package-manager-winget)
4. For the initial Perseus download, the user fills out the form and accepts the license on the official download page. Once the user provides the archive or the extracted directory, the agent resumes setup and verification. If the client or operating system prompts for permission, ask the user to grant it. [Official Perseus download](https://maxquant.org/download_asset/perseus/latest)

To update the skills, pull the latest version of this repository, then rerun the installer with the same arguments and verify the result with `--check`. The installer synchronizes complete skill directories and checks their contents. Each installation stores its custom sessions and Perseus path settings locally.

### Codex Install

Run the installer with Python 3.9 or later from the target project's root. It writes the skills to `.agents/skills/`. To use them across projects, add `--global` to both the installation and verification commands. The commands below use this repository as the target project. [Repository installer](scripts/install_skills.py) · [Codex skill directories](https://learn.chatgpt.com/docs/build-skills#where-codex-loads-local-skills)

```powershell
python -B scripts/install_skills.py --list
python -B scripts/install_skills.py --agent codex
python -B scripts/install_skills.py --agent codex --check
```

### Claude Code Install

Use `--agent claude-code` to install the skills in the target project's `.claude/skills/` directory. To use them across projects, add `--global` to both commands. [Claude Code skill directories](https://code.claude.com/docs/en/skills#where-skills-live)

```powershell
python -B scripts/install_skills.py --agent claude-code
python -B scripts/install_skills.py --agent claude-code --check
```

### WorkBuddy Install

In your local WorkBuddy workspace, use `--dest` to specify a skill directory that your WorkBuddy version recognizes. The example uses `.agents/skills/` under the workspace. After verification, check that all six skills appear under **Skills → Installed** in WorkBuddy. [WorkBuddy skill directories](https://developer.cloud.tencent.com/techpedia/2610/20530) · [WorkBuddy skill management](https://cloud.tencent.com/document/product/1831/134432)

```powershell
python -B scripts/install_skills.py --dest .agents/skills
python -B scripts/install_skills.py --dest .agents/skills --check
```

### npx Install

For manual installation, open PowerShell in the target project's root. Run `node --version` to check that Node.js is version 22.20.0 or later. Then run the commands below to install all six skills from GitHub and list the installed skills. To install from a clean local copy of the repository, set `$source` to its absolute path. [skills CLI commands](https://github.com/vercel-labs/skills/blob/main/docs/commands.md)

```powershell
$source = 'https://github.com/fromYuechenimportQi/perseus_proteomics_skill'
npx --yes skills@1.10.1 add $source --agent codex --skill '*' --yes --copy
npx --yes skills@1.10.1 list --agent codex
```

For Claude Code, replace `--agent codex` with `--agent claude-code` in both commands. For WorkBuddy workspaces that recognize `.agents/skills/`, use the commands as written. To use the skills across projects, add `--global` to both commands. Once you see all six skills in the list, set up Perseus. When updating an existing installation with custom sessions or local configuration you want to keep, use the repository installer.

### Chatbox and other agents

Chatbox Desktop can read skills from `~/.agents/skills/` or `~/.claude/skills/` in Work Mode. You can also open the local skills folder in Chatbox and use `--dest` to install the full set there. To run a session, enable code execution in Work Mode and select your working directory. [Chatbox Work Mode configuration](https://chatboxai.app/en/guide/work-mode/configuration)

```powershell
python -B scripts/install_skills.py --dest 'D:\path\to\agent\skills'
python -B scripts/install_skills.py --dest 'D:\path\to\agent\skills' --check
```

For other agents that support local `SKILL.md` files, use the same commands with the agent's skill directory.

### Set up Perseus and start using the skills

Download Perseus 3.0.1, extract the full archive, and install .NET 8 Desktop Runtime. Give your agent the directory containing `bin/PerseusCmd.dll` so it can register the path for the installed skill set. [Installation and shared path setup](skills/perseus-proteomics-router/references/installation.md)

In a new chat, ask “What can I do with the Perseus proteomics skill?” to explore the available tasks, or describe your input format and analysis goal.

## Skill index

Ask your agent “What can I do with the Perseus proteomics skill?” to see the full list of skills and when to use them. [perseus-proteomics-router](skills/perseus-proteomics-router/SKILL.md)

| Skill | Purpose |
| --- | --- |
| [perseus-uniprot-annotation](skills/perseus-uniprot-annotation/SKILL.md) | Prepare annotation files keyed by UniProt accession to add gene names and GO annotations to proteins. |
| [perseus-activities-skill](skills/perseus-activities-skill/SKILL.md) | Look up Perseus activities and parameters, then create and validate session XML files. |
| [perseus-proteomics-workflow-skill](skills/perseus-proteomics-workflow-skill/SKILL.md) | Reuse global proteomics workflows for MaxQuant DDA and DIA-NN DIA data. |
| [perseus-phosphoproteomics-workflow-skill](skills/perseus-phosphoproteomics-workflow-skill/SKILL.md) | Reuse phosphorylation site workflows for MaxQuant DDA and Spectronaut DIA data. |
| [perseus-customize-workflow](skills/perseus-customize-workflow/SKILL.md) | Save and summarize multiple custom sessions locally, and list the saved workflows for users to choose from. |
