from __future__ import annotations

from core.scripts.generic_handlers import build_action_class

TYPE_SPEC = {
    "domain": "Editor",
    "family": "Import",
    "type": "ReimportData",
    "domain_slug": "editor",
    "family_slug": "import",
    "type_slug": "reimport_data",
    "asset_class": "ReimportData",
    "factory_hint": "",
    "parent_class": "",
    "create_strategy": "template_or_existing",
    "notes": []
}

ReimportDataAction = build_action_class('ReimportDataAction', TYPE_SPEC)
