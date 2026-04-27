# Codex instructions for this framework

Use this repository as a project-independent task compiler for Unreal Editor Python automation.

Project-specific jobs, generated scripts, backlog state, and product docs belong in the consuming project. This framework should remain reusable across Unreal projects and should not hard-code a project name, local repository root, or AI model/provider.

## Preferred workflow
1. Inspect `taxonomy/ue_asset_classification.yaml` and `manifests/template_index.yaml`.
2. Follow `config -> script -> operation`.
3. Edit YAML operation files under `domains/**/configs/**` when a reusable config change is required.
4. Edit the handler or core script only when the config layer cannot express the task.
5. Scaffold job JSON with `python tools/scaffold_job_json.py --root . --domain <domain> --family <family> --type <type> --output <jobs-dir>/<name>.json`.
6. Merge source jobs with `python tools/merge_jobs.py --root . --jobs-dir <jobs-dir> --task-name <task_name>`.
   - Merged artifacts are emitted under `<jobs-dir>/_merged/` (default `jobs/_merged/` when no task-scoped override is used).
7. Execute with `python tools/execute_merged.py --project <uproject> --editor-cmd <UnrealEditor-Cmd.exe> --merged-json <...> --merged-entry <...> --backup-dir <...> --print-only`.
8. Or use `python tools/prepare_and_run.py --root . --jobs-dir jobs/<task_scope> --task-name <task_name> --project <uproject> --editor-cmd <UnrealEditor-Cmd.exe> --print-only`.
9. Remove `--print-only` when ready.

## Constraints
- YAML is for humans and Codex.
- Unreal runtime consumes JSON plans, not YAML.
- All editor-file access must enter through this framework. Prefer `Editor/Audit/AssetReport` for read-only inspection and `Editor/Automation/PythonScript` only when an audit cannot be expressed through the reusable report action yet.
- Geometry-first widget audits must fail on `root_resolution=unavailable`, `surface_status=missing_root_widget`, or `lookup_only_no_root`; lookup-only widget-name coverage cannot satisfy layout or placement truth.
- Do not use one-off scripts under `Saved/` as the primary access path for Blueprint, DataAsset, WidgetBlueprint, Input, GameplayEffect, map, mesh, material, or other editor-owned files.
- Keep the local Unreal Python API snapshot under `references/ue_python_api/` refreshed with `powershell -ExecutionPolicy Bypass -File tools/update_ue_python_api_reference.ps1` and consult that snapshot before falling back to live Epic documentation.
- Use `tools/query_ue_python_api_reference.py` for offline symbol lookup against the local snapshot before attempting network access.
- When a type uses `template_or_existing`, prefer `source.template_asset_path`.
- Keep operations for one asset in separate source files. Let the merge tool merge them.
- Use caller-owned task-scoped jobs directories for project work; pass `--jobs-dir` when merging or using the wrapper.
- `--jobs-dir` may be relative to the framework root or repo-relative from the current working directory; if both resolutions exist and differ, wrapper preflight fails as ambiguous.
- Treat `--print-only` as a real preflight: valid project, editor-cmd, merged-json, and merged-entry paths are still required.
- `execute_merged.py` preflight also requires a valid merged task plan (`schema/groups/operations`) and returns structured JSON failures.
