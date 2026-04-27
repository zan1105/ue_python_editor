from __future__ import annotations

import argparse
import json
from datetime import datetime
from pathlib import Path
from typing import Optional

import yaml


def slugify(text: str) -> str:
    return ''.join(ch.lower() if ch.isalnum() else '_' for ch in text).strip('_')


def load_index(root: Path) -> list[dict]:
    return yaml.safe_load((root / 'manifests' / 'template_index.yaml').read_text(encoding='utf-8'))['templates']


def resolve_template(root: Path, domain: str, family: str, type_name: str) -> tuple[dict, Path]:
    for item in load_index(root):
        if item['domain'].lower() == domain.lower() and item['family'].lower() == family.lower() and item['type'].lower() == type_name.lower():
            return item, root / item['template_path']
    raise SystemExit(f'Template not found for {domain}/{family}/{type_name}')


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument('--domain', required=True)
    parser.add_argument('--family', required=True)
    parser.add_argument('--type', dest='type_name', required=True)
    parser.add_argument('--output', type=Path, default=None)
    parser.add_argument('--asset-path', default='')
    parser.add_argument('--operation-name', default='')
    parser.add_argument('--operation-id', default='')
    args = parser.parse_args()

    item, template_path = resolve_template(args.root, args.domain, args.family, args.type_name)
    data = yaml.safe_load(template_path.read_text(encoding='utf-8'))
    ts = datetime.now().strftime('%Y%m%d_%H%M%S')
    slug = f"{item['domain_slug']}_{item['family_slug']}_{item['type_slug']}"
    data.setdefault('meta', {})
    data['meta']['operation_id'] = args.operation_id or f'JOB_{ts}_{slug.upper()}'
    data['meta']['operation_name'] = args.operation_name or f'{slug}.job'
    data['meta']['generated_from_template'] = str(template_path.relative_to(args.root)).replace('\\', '/')
    if args.asset_path:
        data.setdefault('target', {})
        data['target']['asset_path'] = args.asset_path

    out = args.output or (args.root / 'jobs' / f"{data['meta']['operation_id']}.json")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding='utf-8')
    print(json.dumps({'job_json': str(out), 'template': str(template_path)}, ensure_ascii=False, indent=2))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
