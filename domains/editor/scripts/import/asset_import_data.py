from __future__ import annotations

from core.scripts.generic_handlers import build_action_class

TYPE_SPEC = {
    "domain": "Editor",
    "family": "Import",
    "type": "AssetImportData",
    "domain_slug": "editor",
    "family_slug": "import",
    "type_slug": "asset_import_data",
    "asset_class": "AssetImportData",
    "factory_hint": "",
    "parent_class": "",
    "create_strategy": "template_or_existing",
    "notes": []
}

AssetImportDataAction = build_action_class('AssetImportDataAction', TYPE_SPEC)
