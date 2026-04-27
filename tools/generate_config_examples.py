from __future__ import annotations

import argparse
from pathlib import Path
import yaml
import copy


def mutate(data: dict, item: dict) -> dict:
    out = copy.deepcopy(data)
    out.setdefault('meta', {})
    out['meta']['operation_id'] = f"EX_{item['domain_slug'].upper()}_{item['family_slug'].upper()}_{item['type_slug'].upper()}"
    out['meta']['operation_name'] = f"{item['domain_slug']}.{item['family_slug']}.{item['type_slug']}.example"
    out['meta']['tags'] = sorted(set(out['meta'].get('tags', []) + ['example']))
    if item['type'] == 'PythonScript':
        out['target']['asset_path'] = f"./generated/{item['domain_slug']}_{item['family_slug']}_{item['type_slug']}.py"
    else:
        out['target']['asset_path'] = f"/Game/Examples/{item['domain']}/{item['family']}/{item['type']}/EX_{item['type']}"
    if item['create_strategy'] == 'import_or_existing':
        out.setdefault('source', {})
        out['source']['import_file'] = f"D:/SourceAssets/{item['type']}.fbx"
    if item['create_strategy'] == 'template_or_existing':
        out.setdefault('source', {})
        out['source']['template_asset_path'] = f"/Game/Templates/{item['type']}/T_{item['type']}"
    return out


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--root', default=Path(__file__).resolve().parents[1], type=Path)
    parser.add_argument('--out', default=None)
    args = parser.parse_args()
    root = args.root
    out_root = Path(args.out) if args.out else root/'examples'/'source_operations'
    index = yaml.safe_load((root/'manifests'/'template_index.yaml').read_text(encoding='utf-8'))
    generated = []
    for item in index['templates']:
        template = yaml.safe_load((root/item['template_path']).read_text(encoding='utf-8'))
        ex = mutate(template, item)
        out_path = out_root/item['domain_slug']/item['family_slug']/f"{item['type_slug']}.example.yaml"
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(yaml.safe_dump(ex, sort_keys=False, allow_unicode=True), encoding='utf-8')
        generated.append(str(out_path.relative_to(root)))
    print(yaml.safe_dump({'generated_examples': generated}, sort_keys=False, allow_unicode=True))


if __name__ == '__main__':
    main()
