# Workflow

1. Choose a framework root, normally the `ue_python_editor` directory.
2. Choose a caller-owned jobs directory for project work, for example `<project>/Tools/ue_python_editor_jobs/<task_scope>`.
3. Create or edit one JSON operation per intended editor asset change.
4. Scaffold from a template when useful:
   `python <framework>/tools/scaffold_job_json.py --root <framework> --domain <domain> --family <family> --type <type> --output <jobs-dir>/<job>.json`
5. Merge compatible jobs:
   `python <framework>/tools/merge_jobs.py --root <framework> --jobs-dir <jobs-dir> --task-name <task-name> --backup-root <backup-root>`
6. Preflight or execute:
   `python <framework>/tools/prepare_and_run.py --root <framework> --jobs-dir <jobs-dir> --task-name <task-name> --project <project.uproject> --editor-cmd <UnrealEditor-Cmd.exe> --print-only`
7. Remove `--print-only` only after reviewing the merged plan, entry script, backup location, and preflight command.

Framework changes should be validated with:

```bash
python tools/validate_framework.py --root .
python -m py_compile <changed-python-files>
```
