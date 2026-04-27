# UE Python Editor Codex Rules

Use this directory as a project-independent task compiler and execution wrapper for Unreal Editor Python automation.

## Boundaries
- Keep framework code, reusable templates, handlers, taxonomy, and generic examples inside this repository.
- Keep game-project jobs, generated project scripts, backlog state, and product-specific docs in the consuming project.
- Do not hard-code project names, repository paths, or AI model/provider names in framework files.
- Treat `.uproject`, `UnrealEditor-Cmd`, source job directories, and backup directories as caller-provided inputs.

## Workflow
1. Inspect `taxonomy/ue_asset_classification.yaml` and `manifests/template_index.yaml`.
2. Prefer `config -> script -> operation`.
3. Patch YAML operation templates before handlers when the behavior is reusable.
4. Patch handlers or `core/scripts` only when templates cannot express the behavior.
5. Put source job JSON files in a caller-owned jobs directory when the work is project-specific.
6. Merge with `tools/merge_jobs.py --root <framework-root> --jobs-dir <jobs-dir> --task-name <task>`.
7. Execute or preflight with `tools/prepare_and_run.py` or `tools/execute_merged.py`.

## Validation
- Run `python tools/validate_framework.py --root .` after template, handler, manifest, or taxonomy changes.
- Run `python -m py_compile` on changed Python files.
- For execution changes, run `prepare_and_run.py --print-only` with a real `.uproject`, editor command, and at least one job.
