from __future__ import annotations

import argparse
import copy
import json
import re
import shutil
import os
from collections import OrderedDict
from datetime import datetime
from pathlib import Path
from typing import Any


def deep_merge(a: Any, b: Any) -> Any:
    if isinstance(a, dict) and isinstance(b, dict):
        out = dict(a)
        for k, v in b.items():
            out[k] = deep_merge(out[k], v) if k in out else copy.deepcopy(v)
        return out
    if isinstance(a, list) and isinstance(b, list):
        return list(a) + list(b)
    return copy.deepcopy(b)


def can_merge(op: dict) -> tuple[bool, tuple[str, str, str, str]]:
    merge = op.get('merge', {})
    key = (
        op.get('target', {}).get('asset_path', ''),
        op.get('handler', {}).get('module', ''),
        op.get('handler', {}).get('class', ''),
        merge.get('compatibility_bucket', 'default'),
    )
    return bool(merge.get('allow_same_target_merge', False) and all(key[:3])), key


def merge_two(a: dict, b: dict) -> dict:
    out = copy.deepcopy(a)
    out.setdefault('meta', {})
    out['meta']['operation_id'] = f"{a.get('meta', {}).get('operation_id', 'A')}__MERGED__{b.get('meta', {}).get('operation_id', 'B')}"
    out['meta']['operation_name'] = f"{a.get('meta', {}).get('operation_name', 'A')} + {b.get('meta', {}).get('operation_name', 'B')}"
    out['params'] = deep_merge(a.get('params', {}), b.get('params', {}))
    out.setdefault('debug', {})
    out['debug']['source_job_files'] = list(a.get('debug', {}).get('source_job_files', [])) + list(b.get('debug', {}).get('source_job_files', []))
    return out


def safe_name(text: str) -> str:
    text = re.sub(r'[^A-Za-z0-9._-]+', '_', text).strip('_')
    return text or 'task'


def entry_text(root: Path, plan: Path, summary: Path) -> str:
    return (
        'from __future__ import annotations\n'
        'import sys\n'
        f"FRAMEWORK_ROOT = r'{root.as_posix()}'\n"
        f"PLAN_PATH = r'{plan.as_posix()}'\n"
        f"SUMMARY_PATH = r'{summary.as_posix()}'\n"
        'if FRAMEWORK_ROOT not in sys.path: sys.path.insert(0, FRAMEWORK_ROOT)\n'
        'from core.scripts.runtime import run_plan_file\n'
        'run_plan_file(PLAN_PATH, SUMMARY_PATH)\n'
    )


def has_uproject(path: Path) -> bool:
    return path.exists() and path.is_dir() and any(path.glob('*.uproject'))


def default_backup_root(root: Path) -> Path:
    env_backup_root = os.environ.get('UE_PYTHON_EDITOR_BACKUP_ROOT', '').strip()
    if env_backup_root:
        return Path(env_backup_root).expanduser().resolve()

    legacy_project_root = root.parents[1] if len(root.parents) > 1 else None
    if legacy_project_root is not None and has_uproject(legacy_project_root):
        return legacy_project_root / 'Saved' / 'Logs' / 'ue_python_editor_jobs'

    return root / 'jobs' / '_backups'


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument('--jobs-dir', type=Path, default=None)
    parser.add_argument('--task-name', default='codex_task')
    parser.add_argument('--job', action='append', dest='jobs')
    parser.add_argument('--task-description', type=Path, default=None)
    parser.add_argument('--backup-root', type=Path, default=None)
    args = parser.parse_args()

    root = args.root.resolve()
    jobs_dir = (args.jobs_dir or (root / 'jobs')).resolve()
    merged_dir = jobs_dir / '_merged'
    merged_dir.mkdir(parents=True, exist_ok=True)

    job_paths: list[Path]
    if args.jobs:
        job_paths = [Path(x).resolve() for x in args.jobs]
    else:
        job_paths = sorted(p.resolve() for p in jobs_dir.glob('*.json'))
    if not job_paths:
        raise SystemExit('No job json files found')

    ops: list[dict] = []
    for path in job_paths:
        data = json.loads(path.read_text(encoding='utf-8'))
        data.setdefault('debug', {})
        data['debug']['source_job_files'] = [str(path)]
        ops.append(data)

    merged_map: OrderedDict[tuple[str, str, str, str] | tuple[str, str], dict] = OrderedDict()
    passthrough_index = 0
    for op in ops:
        mergeable, key = can_merge(op)
        if mergeable:
            if key in merged_map:
                merged_map[key] = merge_two(merged_map[key], op)
            else:
                merged_map[key] = copy.deepcopy(op)
        else:
            passthrough_index += 1
            merged_map[(f'passthrough', str(passthrough_index))] = copy.deepcopy(op)

    merged_ops = list(merged_map.values())
    groups = [
        {
            'asset_path': op.get('target', {}).get('asset_path', ''),
            'handler_signature': {
                'module': op.get('handler', {}).get('module', ''),
                'class': op.get('handler', {}).get('class', ''),
                'create_strategy': op.get('strategy', {}).get('create_strategy', ''),
            },
            'operations': [op],
        }
        for op in merged_ops
    ]

    ts = datetime.now().strftime('%Y%m%d_%H%M%S')
    base = safe_name(args.task_name)
    merged_json = merged_dir / f'{base}.{ts}.merged.json'
    merged_entry = merged_dir / f'{base}.{ts}.entry.py'
    merged_summary = merged_dir / f'{base}.{ts}.summary.json'

    plan = {
        'schema': {'id': 'ue.task.plan', 'version': '1.0.0'},
        'meta': {'task_name': args.task_name, 'generated_at': ts, 'source_jobs': [str(p) for p in job_paths]},
        'groups': groups,
    }
    merged_json.write_text(json.dumps(plan, ensure_ascii=False, indent=2), encoding='utf-8')
    merged_entry.write_text(entry_text(root, merged_json, merged_summary), encoding='utf-8')

    backup_parent = (args.backup_root.expanduser().resolve() if args.backup_root else default_backup_root(root))
    backup_root = backup_parent / f'{ts}_{base}'
    backup_root.mkdir(parents=True, exist_ok=True)
    src_backup = backup_root / 'source_jobs'
    src_backup.mkdir(exist_ok=True)
    for p in job_paths:
        shutil.copy2(p, src_backup / p.name)
    if args.task_description and args.task_description.exists():
        shutil.copy2(args.task_description, backup_root / args.task_description.name)
    shutil.copy2(merged_json, backup_root / merged_json.name)
    shutil.copy2(merged_entry, backup_root / merged_entry.name)

    report = {
        'task_name': args.task_name,
        'jobs_dir': str(jobs_dir),
        'source_job_count': len(job_paths),
        'merged_operation_count': len(merged_ops),
        'merged_json': str(merged_json),
        'merged_entry': str(merged_entry),
        'merged_summary': str(merged_summary),
        'backup_dir': str(backup_root),
    }
    (backup_root / 'merge_report.json').write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
