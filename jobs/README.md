# Jobs

This directory is a local scratch area for generic examples and ad-hoc framework checks.

Project-specific source jobs should live in the consuming project, not in the framework repository. Use a caller-owned directory such as `<project>/Tools/ue_python_editor_jobs/<task_scope>/`, then pass it with `--jobs-dir`.

Merged artifacts are written under `<jobs-dir>/_merged/` when `--jobs-dir` is supplied. If no jobs directory is supplied, merge output defaults to `jobs/_merged/`.
