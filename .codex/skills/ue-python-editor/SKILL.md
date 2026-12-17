---
name: ue-python-editor
description: Scaffold, merge, preflight, and execute project-independent Unreal Editor Python automation jobs with ue_python_editor. Use when Codex needs to create or modify Unreal assets through reusable JSON/YAML operation templates, inspect editor-owned assets, merge task-scoped jobs, run UnrealEditor-Cmd preflights, or update the ue_python_editor framework itself.
---

# UE Python Editor

Use this skill for Unreal Editor asset/resource automation through the `ue_python_editor` framework.

## Workflow
1. Read the consuming project's instructions first when the request is project-specific.
2. Read `.codex/AGENTS.md` in this framework root.
3. Inspect `taxonomy/ue_asset_classification.yaml` and `manifests/template_index.yaml`.
4. Follow `config -> script -> operation`.
5. Put project-specific source jobs in the consuming project's jobs directory, not in the framework, unless the user is creating a generic example.
6. Merge jobs with `tools/merge_jobs.py` and run `tools/execute_merged.py`, or use `tools/prepare_and_run.py` for both steps.
7. Use `--print-only` as a real preflight with valid paths. With UE 5.9 add `--agent-mode` for unattended execution and retain it on the real run. Inspect the fresh process result, operation summary and actual asset report. For older builds omit the flag.

## Rules
- Do not hard-code project names, local repository roots, or AI model/provider names.
- Use caller-provided `--root`, `--jobs-dir`, `--project`, `--editor-cmd`, and `--backup-root` paths.
- Patch YAML templates before Python handlers when the behavior is reusable.
- Keep one source job JSON per target asset unless merge compatibility is already clear.
- Leave generated source jobs, merged plans, entry scripts, summaries, and backup logs in the caller-owned workspace.
- Use `tools/query_ue_python_api_reference.py --version <major.minor> --symbol <name>` to consult the matching snapshot. For plugin-specific symbols check the verified editor's PythonScriptingTools read-only symbol lookup.

## References
- `references/workflow.md`
- `references/job-schema.md`
- `README.md`
- `docs/architecture.md`
