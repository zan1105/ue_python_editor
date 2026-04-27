# Job Schema Notes

A job JSON is the JSON form of one Unreal Editor operation template.

Important keys:
- `schema.id`, `schema.version`
- `meta.operation_id`, `meta.operation_name`, `meta.generated_from_template`
- `handler.module`, `handler.class`
- `asset.domain`, `asset.family`, `asset.type`
- `target.asset_path`
- `strategy.create_strategy`
- `source`
- `params`
- `params.set_editor_properties`
- `merge.allow_same_target_merge`
- `merge.compatibility_bucket`
- `job.recommended_jobs_dir`

Use project-owned job directories for project work. The framework `jobs/` directory is only for local scratch work or generic examples.

Merged artifacts are written under `<jobs-dir>/_merged/` when `--jobs-dir` is supplied.
