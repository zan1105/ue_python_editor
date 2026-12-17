from __future__ import annotations

import argparse
import json
import os
import platform
import subprocess
import time
from datetime import datetime
from contextlib import ExitStack, contextmanager
from pathlib import Path


def resolve_existing_file(path_text: str, label: str, *, suffix: str | None = None) -> Path:
    path = Path(path_text).expanduser().resolve()
    if not path.exists():
        raise ValueError(f'{label} not found: {path}')
    if not path.is_file():
        raise ValueError(f'{label} is not a file: {path}')
    if suffix and path.suffix.lower() != suffix.lower():
        raise ValueError(f'{label} must end with {suffix}: {path}')
    return path


def _editor_platform_config_dir_name() -> str:
    system = platform.system().lower()
    if system == 'windows':
        return 'WindowsEditor'
    if system == 'darwin':
        return 'MacEditor'
    return 'LinuxEditor'


def resolve_source_control_settings_path(project: Path) -> Path:
    return project.parent / 'Saved' / 'Config' / _editor_platform_config_dir_name() / 'SourceControlSettings.ini'


@contextmanager
def temporarily_disable_source_control(project: Path):
    settings_path = resolve_source_control_settings_path(project)
    original_exists = settings_path.exists()
    original_text = settings_path.read_text(encoding='utf-8') if original_exists else ''

    settings_path.parent.mkdir(parents=True, exist_ok=True)
    disabled_text = '\n'.join(
        (
            '; Temporarily written by ue_python_editor execute_merged.py',
            '[SourceControl.SourceControlSettings]',
            'Provider=None',
            '',
        )
    )
    settings_path.write_text(disabled_text, encoding='utf-8')

    try:
        yield {
            'settings_path': str(settings_path),
            'previous_exists': original_exists,
            'previous_provider': _extract_source_control_provider(original_text),
            'current_provider': 'None',
        }
    finally:
        if original_exists:
            settings_path.write_text(original_text, encoding='utf-8')
        else:
            try:
                settings_path.unlink()
            except FileNotFoundError:
                pass


def _extract_source_control_provider(raw_text: str) -> str:
    for line in raw_text.splitlines():
        stripped = line.strip()
        if stripped.lower().startswith('provider='):
            return stripped.split('=', 1)[1].strip()
    return ''


def resolve_backup_dir(path_text: str) -> Path | None:
    if not path_text:
        return None
    path = Path(path_text).expanduser().resolve()
    if path.exists() and not path.is_dir():
        raise ValueError(f'backup-dir is not a directory: {path}')
    path.mkdir(parents=True, exist_ok=True)
    return path


def load_plan_summary(merged_json: Path) -> dict:
    try:
        plan = json.loads(merged_json.read_text(encoding='utf-8'))
    except json.JSONDecodeError as exc:
        raise ValueError(f'merged-json is not valid JSON: {exc}') from exc
    if not isinstance(plan, dict):
        raise ValueError('merged-json root must be an object')

    schema = plan.get('schema', {})
    if schema:
        schema_id = schema.get('id', '')
        if schema_id and schema_id != 'ue.task.plan':
            raise ValueError(f'merged-json schema id mismatch: {schema_id}')

    groups = plan.get('groups')
    if not isinstance(groups, list) or not groups:
        raise ValueError('merged-json must contain a non-empty groups list')

    operation_count = 0
    for idx, group in enumerate(groups):
        if not isinstance(group, dict):
            raise ValueError(f'group[{idx}] must be an object')
        operations = group.get('operations')
        if not isinstance(operations, list) or not operations:
            raise ValueError(f'group[{idx}] must contain a non-empty operations list')
        operation_count += len(operations)

    return {
        'group_count': len(groups),
        'operation_count': operation_count,
    }


def build_command(editor_cmd: Path, project: Path, merged_entry: Path,
                  agent_result: Path | None = None, timeout: int = 900) -> list[str]:
    command = [
        str(editor_cmd),
        str(project),
        f'-ExecutePythonScript={merged_entry}',
        '-nop4',
    ]
    if agent_result is None:
        return command + ['-unattended', '-nosplash', '-log']
    return command + [
        '-AgentMode', f'-ExitTimeout={timeout}', f'-NoProgressTimeout={min(300, timeout)}',
        f'-ResultFile={agent_result}', f'-AbsLog={agent_result.with_suffix(".log")}',
        '-ini:EditorPerProjectUserSettings:[/Script/ModelContextProtocol.ModelContextProtocolSettings]:bAutoStartServer=False',
    ]


def build_editor_environment(project: Path, merged_entry: Path) -> dict[str, str]:
    env = os.environ.copy()
    env['UE_PYTHON_EDITOR_PROJECT_ROOT'] = str(project.parent.resolve())
    env['UE_PYTHON_EDITOR_MERGED_ENTRY'] = str(merged_entry.resolve())
    return env


def derive_summary_output_path(merged_entry: Path) -> Path:
    entry_name = merged_entry.name
    if entry_name.endswith('.entry.py'):
        return merged_entry.with_name(entry_name[:-len('.entry.py')] + '.summary.json')
    return merged_entry.with_suffix('.summary.json')


def load_runtime_summary(summary_path: Path) -> dict | None:
    if not summary_path.exists() or not summary_path.is_file():
        return None
    try:
        payload = json.loads(summary_path.read_text(encoding='utf-8'))
    except Exception:
        return None
    return payload if isinstance(payload, dict) else None


def agent_proof_error(result: dict, started: int) -> str | None:
    """A clean process exit alone cannot prove a merged job ran."""
    for key in ('agent_result', 'summary_output'):
        path = Path(result[key])
        if not path.is_file() or path.stat().st_mtime_ns < started:
            return f'Missing or stale {key}'
    process = load_runtime_summary(Path(result['agent_result']))
    if not process or process.get('agent_mode') is not True:
        return 'Missing UE AgentMode result'
    result['agent_reason'] = process.get('reason')
    log = process.get('log')
    if process.get('exit_code') != 0 or process.get('reason') != 'ok' or not isinstance(log, dict) or log.get('errors') != 0:
        return 'Unclean UE AgentMode result. Inspect the result file and editor log.'
    summary = result.get('runtime_summary') or {}
    count = result['plan_summary']['operation_count']
    if (summary.get('total_operations') != count or summary.get('success_operations') != count
            or summary.get('failed_operations') != 0):
        return 'Runtime operation counts do not match the merged plan'
    return None


def write_result(backup_dir: Path | None, result: dict) -> None:
    if backup_dir is not None:
        (backup_dir / 'execution_result.json').write_text(
            json.dumps(result, ensure_ascii=False, indent=2),
            encoding='utf-8',
        )


def write_execution_command(backup_dir: Path | None, display_command: str) -> None:
    if backup_dir is not None:
        (backup_dir / 'execution_command.txt').write_text(display_command + '\n', encoding='utf-8')


def print_and_persist(result: dict, backup_dir: Path | None) -> None:
    write_result(backup_dir, result)
    print(json.dumps(result, ensure_ascii=False, indent=2))


def fail_preflight(result: dict, backup_dir: Path | None, message: str) -> int:
    result['status'] = 'preflight_failed'
    result['preflight_ok'] = False
    result['error'] = message
    result['returncode'] = 1
    print_and_persist(result, backup_dir)
    return 1


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument('--project', default=os.environ.get('UE_PROJECT', ''))
    parser.add_argument('--editor-cmd', default=os.environ.get('UE_EDITOR_CMD', ''))
    parser.add_argument('--merged-json', required=True)
    parser.add_argument('--merged-entry', required=True)
    parser.add_argument('--backup-dir', default='')
    parser.add_argument('--print-only', action='store_true')
    parser.add_argument('--keep-source-control', action='store_true')
    parser.add_argument('--agent-mode', action='store_true', help='Use UE 5.9 unattended mode and verify process and task results')
    parser.add_argument('--exit-timeout', type=int, default=900, help='AgentMode time limit in seconds')
    args = parser.parse_args()
    if args.agent_mode and args.exit_timeout <= 0:
        parser.error('--exit-timeout must be positive')

    result = {
        'timestamp': datetime.now().isoformat(),
        'project': '',
        'editor_cmd': '',
        'merged_json': '',
        'merged_entry': '',
        'command': [],
        'display_command': '',
        'print_only': args.print_only,
        'executed': False,
        'returncode': None,
        'status': 'initialized',
        'preflight_ok': False,
        'preflight_checks': [],
    }

    backup_dir: Path | None = None
    try:
        backup_dir = resolve_backup_dir(args.backup_dir)
    except ValueError as exc:
        return fail_preflight(result, None, str(exc))

    result['backup_dir'] = str(backup_dir) if backup_dir is not None else ''

    try:
        if not args.project or not args.editor_cmd:
            raise ValueError('Both --project and --editor-cmd are required (or set UE_PROJECT / UE_EDITOR_CMD).')

        project = resolve_existing_file(args.project, 'project')
        result['preflight_checks'].append({'name': 'project_file', 'result': 'pass', 'path': str(project)})

        editor_cmd = resolve_existing_file(args.editor_cmd, 'editor-cmd')
        result['preflight_checks'].append({'name': 'editor_cmd_file', 'result': 'pass', 'path': str(editor_cmd)})

        merged_json = resolve_existing_file(args.merged_json, 'merged-json', suffix='.json')
        result['preflight_checks'].append({'name': 'merged_json_file', 'result': 'pass', 'path': str(merged_json)})

        merged_entry = resolve_existing_file(args.merged_entry, 'merged-entry', suffix='.py')
        result['preflight_checks'].append({'name': 'merged_entry_file', 'result': 'pass', 'path': str(merged_entry)})

        plan_summary = load_plan_summary(merged_json)
        result['preflight_checks'].append(
            {
                'name': 'merged_plan_summary',
                'result': 'pass',
                'group_count': plan_summary['group_count'],
                'operation_count': plan_summary['operation_count'],
            }
        )

        agent_result = None
        if args.agent_mode:
            agent_result = (backup_dir or merged_entry.parent) / (merged_entry.stem + '.result.json')
            result['agent_result'] = str(agent_result)
        cmd = build_command(editor_cmd, project, merged_entry, agent_result, args.exit_timeout)
        display_command = subprocess.list2cmdline(cmd)
        write_execution_command(backup_dir, display_command)

        result['project'] = str(project)
        result['editor_cmd'] = str(editor_cmd)
        result['merged_json'] = str(merged_json)
        result['merged_entry'] = str(merged_entry)
        result['summary_output'] = str(derive_summary_output_path(merged_entry))
        result['command'] = cmd
        result['display_command'] = display_command
        result['plan_summary'] = plan_summary
        result['preflight_ok'] = True
        result['status'] = 'preflight_ready'
    except ValueError as exc:
        return fail_preflight(result, backup_dir, str(exc))

    if args.print_only:
        result['status'] = 'print_only'
        result['returncode'] = 0
        print_and_persist(result, backup_dir)
        return 0

    started = time.time_ns()
    try:
        with ExitStack() as stack:
            if not args.keep_source_control:
                result['source_control_override'] = stack.enter_context(temporarily_disable_source_control(project))
            cp = subprocess.run(result['command'], check=False, env=build_editor_environment(project, merged_entry),
                                timeout=args.exit_timeout + 60 if args.agent_mode else None)
    except subprocess.TimeoutExpired:
        result.update(executed=True, status='outer_timeout', returncode=124)
        print_and_persist(result, backup_dir)
        return 124
    except OSError as exc:
        result['status'] = 'launch_error'
        result['launch_error'] = str(exc)
        result['returncode'] = -1
        print_and_persist(result, backup_dir)
        return 1

    result['executed'] = True
    result['status'] = 'executed'
    result['returncode'] = cp.returncode
    runtime_summary = load_runtime_summary(Path(result['summary_output']))
    if runtime_summary is not None:
        result['runtime_summary'] = runtime_summary
        if not args.agent_mode and int(runtime_summary.get('failed_operations', 0) or 0) > 0 and result['returncode'] == 0:
            result['status'] = 'executed_with_plan_failures'
            result['returncode'] = 1
    if args.agent_mode and cp.returncode == 0:
        error = agent_proof_error(result, started)
        if error:
            result.update(status='agent_proof_failed', error=error, returncode=1)
    print_and_persist(result, backup_dir)
    return int(result['returncode'] or 0)


if __name__ == '__main__':
    raise SystemExit(main())
