# UE Python Editor Framework

This framework stores YAML operation templates, merge tooling, and Unreal Python runtime handlers for project-independent Unreal Editor automation. Consuming projects own their job JSON, generated project scripts, backlog state, and product-specific documentation.

Key paths:
- `manifests/template_index.yaml`: template lookup index
- `domains/editor/configs/audit/asset_report.yaml`: reusable read-only asset audit template for editor-file inspection
- `docs/animation_authoring.md`: animation-specific authoring DSL for Montage, BlendSpace, IKRig, IKRetargeter, PoseAsset, and related assets
- `jobs/`: local scratch area for generic examples and ad-hoc framework checks
- `jobs/_merged/`: default merged plans and Unreal entry scripts location when merging from `jobs/`
- `tools/scaffold_job_json.py`: scaffold a JSON job from a YAML template
- `tools/merge_jobs.py`: merge compatible jobs and create backups; merged artifacts are written under `<jobs-dir>/_merged/` when `--jobs-dir` is passed
- `tools/execute_merged.py`: preflight and optionally execute the UnrealEditor-Cmd command; validates merged-plan JSON structure and emits structured JSON on preflight failures
- `tools/prepare_and_run.py`: convenience wrapper for merge + execute using the current Python interpreter; also accepts `--jobs-dir` with ambiguity guard for root-relative vs cwd-relative resolution
- `tools/query_ue_python_api_reference.py`: resolve Unreal Python symbols against the local snapshot without live network lookup

Preferred order: config -> script -> operation.

Animation authoring:
- Animation templates now expose `params.factory_properties` for passing UE factory settings such as `target_skeleton`, `preview_skeletal_mesh`, or `source_animation` directly into asset creation.
- Animation templates also expose `params.animation_authoring`, a declarative step list that can set properties, replace arrays/maps, resolve IK controllers, call arbitrary UE Python methods or classmethods, and bake handcrafted Control Rig motion back into `AnimSequence` assets.
- Use `params.animation_authoring` when the desired motion/setup cannot be expressed as plain `set_editor_properties`.

Niagara / VFX authoring:
- Use `domains/vfx/configs/niagara/niagara_system.yaml` plus `params.niagara_system` for recipe-driven effect assembly.
- `params.factory_properties` now flows into Unreal factories, so Niagara systems and emitters can be created from copy sources instead of empty shells.
- For bespoke looks that exceed the declarative layer, use inline `custom_python`. See `docs/vfx_workflow.md`.

Read-only editor-file access policy:
- All Blueprint/DataAsset/Widget/Input/Map/Material and other editor-file inspection must run through this framework.
- Prefer `Editor/Audit/AssetReport` for inventories, class counts, registry-tag export, referencer scans, dependency scans, and selected property dumps.
- Do not create ad-hoc `Saved/*.py` probes for editor-file access when the same inspection can be expressed as a task-scoped `ue_python_editor` job.
- For geometry-first widget audits, treat `root_resolution=unavailable`, `surface_status=missing_root_widget`, and `lookup_only_no_root` as failure states; lookup-by-name coverage alone is not a pass.

UE Python API reference:
- Keep a local snapshot under `references/ue_python_api/`.
- Refresh it with `powershell -ExecutionPolicy Bypass -File tools/update_ue_python_api_reference.ps1`.
- Use `powershell -ExecutionPolicy Bypass -File tools/update_ue_python_api_reference.ps1 -Symbols EditorAssetLibrary,AssetRegistryHelpers` when local class pages are required for offline lookup.
- When `ue_python_editor` needs Unreal Python API semantics or symbol lookup, consult the local snapshot first and only fall back to the live Epic docs when the snapshot is missing or clearly stale.
- New snapshots are isolated by version. See `references/ue_python_api/README.md` for the active version and exact-version queries.

### Unattended UE 5.9 jobs

Add `--agent-mode --exit-timeout 900` to `prepare_and_run.py` or `execute_merged.py` during preflight and execution. This keeps full editor Python support and suppresses automatic MCP startup for that process. The editor writes a separate log and process result beside the job backup. A successful run requires a clean exit, a fresh AgentMode result without logged errors and a fresh summary matching every merged operation. Check the intended asset readback as well.

The outer timeout is 60 seconds longer than the engine limit. Inspect the backup and target state after any interruption before rerunning a write. Use `--keep-source-control` to leave the project source control settings file untouched. Omit `--agent-mode` on older editors.

Project jobs:
- Keep project-specific source jobs in the consuming project, for example `<project>/Tools/ue_python_editor_jobs/<task_scope>/`.
- Pass that directory with `--jobs-dir` to `merge_jobs.py` or `prepare_and_run.py`.
- Pass `--backup-root` when the project wants backups under a project-owned log directory.

`--jobs-dir` may be passed either relative to the framework root or as a repo-relative path from the current working directory; if both resolutions exist and differ, preflight fails and requires an unambiguous path.
