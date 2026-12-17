from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path


def resolve_existing_file(path_text: str, label: str) -> Path:
    path = Path(path_text).expanduser().resolve()
    if not path.exists():
        raise SystemExit(f'{label} not found: {path}')
    if not path.is_file():
        raise SystemExit(f'{label} is not a file: {path}')
    return path


def resolve_existing_dir(path: Path, label: str) -> Path:
    resolved = path.expanduser().resolve()
    if not resolved.exists():
        raise SystemExit(f'{label} not found: {resolved}')
    if not resolved.is_dir():
        raise SystemExit(f'{label} is not a directory: {resolved}')
    return resolved


def resolve_jobs_dir(root: Path, jobs_dir: Path | None) -> Path | None:
    if jobs_dir is None:
        return None
    if jobs_dir.is_absolute():
        return resolve_existing_dir(jobs_dir, 'jobs-dir')

    root_relative = (root / jobs_dir).resolve()
    cwd_relative = jobs_dir.expanduser().resolve()
    root_exists = root_relative.exists()
    cwd_exists = cwd_relative.exists()

    if root_exists and cwd_exists and root_relative != cwd_relative:
        raise SystemExit(
            'jobs-dir is ambiguous between root-relative and cwd-relative paths.\n'
            f'root-relative: {root_relative}\n'
            f'cwd-relative: {cwd_relative}\n'
            'Use an absolute path or a path that resolves uniquely.'
        )
    if root_exists:
        return resolve_existing_dir(root_relative, 'jobs-dir')
    if cwd_exists:
        return resolve_existing_dir(cwd_relative, 'jobs-dir')
    raise SystemExit(
        'jobs-dir not found in either expected resolution mode.\n'
        f'root-relative: {root_relative}\n'
        f'cwd-relative: {cwd_relative}'
    )


def resolve_job_arg(job: str) -> Path:
    path = Path(job).expanduser().resolve()
    if not path.exists():
        raise SystemExit(f'job not found: {path}')
    if not path.is_file():
        raise SystemExit(f'job is not a file: {path}')
    return path


def run_and_capture(command: list[str], step_name: str) -> str:
    cp = subprocess.run(command, capture_output=True, text=True, check=False)
    if cp.returncode != 0:
        message = [
            f'{step_name} failed with exit code {cp.returncode}.',
            f'command: {subprocess.list2cmdline(command)}',
        ]
        if cp.stdout.strip():
            message.append('stdout:')
            message.append(cp.stdout.strip())
        if cp.stderr.strip():
            message.append('stderr:')
            message.append(cp.stderr.strip())
        raise SystemExit('\n'.join(message))
    return cp.stdout


def require_report_field(report: dict, key: str) -> str:
    value = report.get(key, '')
    if not isinstance(value, str) or not value:
        raise SystemExit(f'merge report missing required field: {key}')
    return value


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument('--jobs-dir', type=Path, default=None)
    parser.add_argument('--task-name', required=True)
    parser.add_argument('--project', default='')
    parser.add_argument('--editor-cmd', default='')
    parser.add_argument('--backup-root', type=Path, default=None)
    parser.add_argument('--print-only', action='store_true')
    parser.add_argument('--agent-mode', action='store_true', help='Require UE 5.9 AgentMode process and task evidence')
    parser.add_argument('--exit-timeout', type=int, default=900)
    parser.add_argument('--keep-source-control', action='store_true')
    parser.add_argument('--job', action='append', dest='jobs')
    args = parser.parse_args()
    if args.agent_mode and args.exit_timeout <= 0:
        parser.error('--exit-timeout must be positive')

    root = args.root.resolve()
    if not root.exists():
        raise SystemExit(f'root not found: {root}')
    if not root.is_dir():
        raise SystemExit(f'root is not a directory: {root}')

    merge_script = resolve_existing_file(str(root / 'tools' / 'merge_jobs.py'), 'merge script')
    execute_script = resolve_existing_file(str(root / 'tools' / 'execute_merged.py'), 'execute script')
    jobs_dir = resolve_jobs_dir(root, args.jobs_dir)

    project_text = args.project or os.environ.get('UE_PROJECT', '')
    editor_cmd_text = args.editor_cmd or os.environ.get('UE_EDITOR_CMD', '')
    if not project_text or not editor_cmd_text:
        raise SystemExit('Both --project and --editor-cmd are required (or set UE_PROJECT / UE_EDITOR_CMD).')

    project = resolve_existing_file(project_text, 'project')
    editor_cmd = resolve_existing_file(editor_cmd_text, 'editor-cmd')

    backup_root = args.backup_root
    if backup_root is None:
        backup_root_text = os.environ.get('UE_PYTHON_EDITOR_BACKUP_ROOT', '').strip()
        backup_root = Path(backup_root_text).expanduser().resolve() if backup_root_text else project.parent / 'Saved' / 'Logs' / 'ue_python_editor_jobs'

    merge_cmd = [sys.executable, str(merge_script), '--root', str(root), '--task-name', args.task_name, '--backup-root', str(backup_root)]
    if jobs_dir is not None:
        merge_cmd.extend(['--jobs-dir', str(jobs_dir)])
    for job in args.jobs or []:
        merge_cmd.extend(['--job', str(resolve_job_arg(job))])

    merge_output = run_and_capture(merge_cmd, 'merge_jobs.py')
    try:
        report = json.loads(merge_output)
    except json.JSONDecodeError as exc:
        raise SystemExit(f'merge report was not valid JSON: {exc}') from exc

    merged_json = resolve_existing_file(require_report_field(report, 'merged_json'), 'merged-json')
    merged_entry = resolve_existing_file(require_report_field(report, 'merged_entry'), 'merged-entry')
    backup_dir = resolve_existing_dir(Path(require_report_field(report, 'backup_dir')), 'backup-dir')

    exec_cmd = [
        sys.executable,
        str(execute_script),
        '--project',
        str(project),
        '--editor-cmd',
        str(editor_cmd),
        '--merged-json',
        str(merged_json),
        '--merged-entry',
        str(merged_entry),
        '--backup-dir',
        str(backup_dir),
    ]
    if args.print_only:
        exec_cmd.append('--print-only')
    if args.agent_mode:
        exec_cmd.extend(['--agent-mode', '--exit-timeout', str(args.exit_timeout)])
    if args.keep_source_control:
        exec_cmd.append('--keep-source-control')

    return subprocess.run(exec_cmd, check=False).returncode


if __name__ == '__main__':
    raise SystemExit(main())
