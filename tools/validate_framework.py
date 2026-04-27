from __future__ import annotations

import argparse
import json
from pathlib import Path
import yaml


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--root', default=Path(__file__).resolve().parents[1], type=Path)
    parser.add_argument('--report', default=None)
    args = parser.parse_args()
    root = args.root
    index = yaml.safe_load((root/'manifests'/'template_index.yaml').read_text(encoding='utf-8'))
    errors = []
    for item in index['templates']:
        if not (root/item['template_path']).exists():
            errors.append(f"Missing template: {item['template_path']}")
        if not (root/item['handler_path']).exists():
            errors.append(f"Missing handler: {item['handler_path']}")
    report = {'checked_templates': len(index['templates']), 'errors': errors, 'ok': not errors}
    text = json.dumps(report, ensure_ascii=False, indent=2)
    if args.report:
        Path(args.report).write_text(text, encoding='utf-8')
    print(text)
    return 0 if not errors else 1


if __name__ == '__main__':
    raise SystemExit(main())
