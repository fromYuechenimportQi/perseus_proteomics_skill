# Repository Guidelines

## Project Structure

`skills/` holds the analysis skills. `skills/perseus-activities-skill/` contains the activity catalog, session XML tools, and demo inputs. `skills/perseus-proteomics-workflow-skill/` holds protein-level workflows, and `skills/perseus-phosphoproteomics-workflow-skill/` holds phosphorylation site workflows. Each workflow skill stores its templates in `assets/workflows/` and their documentation in `references/`. Root-level `scripts/`, `tests/`, and `assets/` are reserved for shared resources. Keep user-specific inputs and generated results in a scratch directory.

## Skill Organization

For questions about the capabilities of Perseus Proteomics, including “我能用 Perseus proteomics skill 做什么？”, read [the Router](skills/perseus-proteomics-router/SKILL.md) and use its inventory to list all available subskills. For other Perseus requests, use the Router when you need to choose a skill. Update the Router inventory when adding or retiring a subskill.

All repository skills share the local Perseus 3.0.1 installation. Follow the [installation and shared path guide](skills/perseus-proteomics-router/references/installation.md) to look up the path, guide an installation, or save a directory supplied by the user.

When adding or migrating a skill, place `manifest.yaml` alongside its `SKILL.md`. Keep the skill's scope and main steps in `SKILL.md`, and instruct the agent to read that manifest when it enters the skill. The agent reads the Markdown dependencies listed in `always_load` in order. Resolve paths relative to the manifest. Link to task-specific references where they are needed.

```yaml
always_load:
  - references/session-format.md
```

## Development and Verification

Run the activity catalog from the repository root to check that names and parameter lookups resolve.

```powershell
$skill = 'skills/perseus-activities-skill'
python -B "$skill/scripts/activity_catalog.py" 'PCA' --tab Matrix
git diff --check
```

For workflow changes, generate a session with `scripts/protein_groups.py` and the skill's demo protein and group files. Run it with the local Perseus 3.0.1.0 installation.

```powershell
$cli = python -B skills/perseus-proteomics-router/scripts/perseus_installation.py get
if ($LASTEXITCODE -ne 0) { throw 'Perseus 3.0.1 is not configured or is unavailable' }
dotnet $cli --runSession workflow.session.xml --save computed
```

The session XML supplies the input paths. Check the exit code and the resulting tables or analysis outputs for the expected rows, columns, and values.

When adding a Python regression test, use `tests/test_<feature>.py` and document its run command in the pull request.

## Style and Naming

Use four spaces for Python indentation and descriptive `snake_case` names. Prefer standard-library tools for reading TSV and writing XML. Use lowercase hyphenated skill directories, and match the directory name to the skill's frontmatter `name` for new skills.

## Commits and Pull Requests

The repository history currently starts with `Initial commit`. Use short, descriptive commit subjects. In pull requests, summarize the affected skills or workflows, list the verification run, and link any related issue.
