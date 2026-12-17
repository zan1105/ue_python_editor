from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Dict, List


SYMBOL_PATTERN = re.compile(
    r'<a[^>]+href="(?P<href>[^"]+)"[^>]*>\s*<code[^>]*>.*?<span class="pre">unreal\.(?P<symbol>[^<]+)</span>',
    re.IGNORECASE | re.DOTALL,
)


def framework_root_from_script() -> Path:
    return Path(__file__).resolve().parents[1]


def select_snapshot(root: Path, version: str | None = None) -> Path:
    base = root / "references" / "ue_python_api"
    active = base / "current.txt"
    if version is None and active.is_file():
        version = active.read_text(encoding="utf-8-sig").strip()
    if version is None:
        return base
    if not re.fullmatch(r"\d+\.\d+", version):
        raise ValueError("expected a major.minor API version")
    candidate = base / "versions" / version
    for path in (candidate, base):
        if snapshot_version(path) == version:
            return path
    raise ValueError(f"No matching offline API. Run tools/update_ue_python_api_reference.ps1 -Version {version}")


def snapshot_version(path: Path) -> str | None:
    index = path / "index.html"
    if not index.is_file():
        return None
    with index.open(encoding="utf-8-sig") as stream:
        match = re.search(r"<title>.*?Unreal Python (\d+\.\d+)\b", stream.read(4096))
    return match[1] if match else None


def load_symbol_index(root: Path, version: str | None = None) -> List[Dict[str, object]]:
    reference_root = select_snapshot(root, version)
    symbol_index_path = reference_root / "symbol_index.json"
    if symbol_index_path.is_file():
        return normalize_symbol_rows(reference_root, json.loads(symbol_index_path.read_text(encoding="utf-8-sig")))

    index_path = reference_root / "index.html"
    if not index_path.is_file():
        raise FileNotFoundError(f"Local UE Python API index missing: {index_path}")

    rows: List[Dict[str, object]] = []
    seen = set()
    for match in SYMBOL_PATTERN.finditer(index_path.read_text(encoding="utf-8-sig")):
        symbol = match.group("symbol").strip()
        href = match.group("href").strip()
        if not symbol or not href or symbol in seen:
            continue
        seen.add(symbol)
        relative_path = href.split("?", 1)[0]
        local_file = reference_root / relative_path
        rows.append(
            {
                "symbol": symbol,
                "href": href,
                "relative_path": relative_path,
                "local_file": str(local_file),
                "local_exists": local_file.is_file(),
            }
        )
    return rows


def normalize_symbol_rows(reference_root: Path, rows: List[Dict[str, object]]) -> List[Dict[str, object]]:
    normalized: List[Dict[str, object]] = []
    for row in rows:
        copy = dict(row)
        relative_path = str(copy.get("relative_path") or "").replace("\\", "/")
        if relative_path:
            local_file = reference_root / relative_path
            copy["local_file"] = str(local_file)
            copy["local_exists"] = local_file.is_file()
        normalized.append(copy)
    return normalized


def query_symbols(root: Path, symbols: List[str], version: str | None = None) -> List[Dict[str, object]]:
    rows = load_symbol_index(root, version)
    by_lower = {str(row["symbol"]).lower(): row for row in rows}
    results: List[Dict[str, object]] = []
    for symbol in symbols:
        clean_symbol = symbol.strip()
        if not clean_symbol:
            continue
        match = by_lower.get(clean_symbol.lower())
        if match is None:
            results.append(
                {
                    "symbol": clean_symbol,
                    "status": "missing",
                    "href": "",
                    "relative_path": "",
                    "local_file": "",
                    "local_exists": False,
                }
            )
            continue
        results.append(
            {
                "symbol": match["symbol"],
                "status": "ok" if bool(match.get("local_exists")) else "index_only",
                "href": match["href"],
                "relative_path": match["relative_path"],
                "local_file": match["local_file"],
                "local_exists": bool(match.get("local_exists")),
            }
        )
    return results


def main() -> None:
    parser = argparse.ArgumentParser(description="Query the local UE Python API reference snapshot.")
    parser.add_argument("--root", default=str(framework_root_from_script()), help="Path to the ue_python_editor framework root")
    parser.add_argument("--version", help="Require an exact major.minor version. Defaults to the last activated snapshot.")
    parser.add_argument("--symbol", action="append", required=True, help="Exact Unreal Python symbol name, for example EditorAssetLibrary")
    args = parser.parse_args()

    root = Path(args.root).resolve()
    try:
        snapshot = select_snapshot(root, args.version)
    except ValueError as exc:
        parser.error(str(exc))
    payload = {
        "reference_root": str(snapshot),
        "version": snapshot_version(snapshot),
        "results": query_symbols(root, list(args.symbol), args.version),
    }
    print(json.dumps(payload, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
