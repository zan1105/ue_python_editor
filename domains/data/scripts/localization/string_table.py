from __future__ import annotations

from core.scripts.generic_handlers import build_action_class

TYPE_SPEC = {
    "domain": "Data",
    "family": "Localization",
    "type": "StringTable",
    "domain_slug": "data",
    "family_slug": "localization",
    "type_slug": "string_table",
    "asset_class": "StringTable",
    "factory_hint": "StringTableFactory",
    "parent_class": "",
    "create_strategy": "special_string_table",
    "notes": []
}

StringTableAction = build_action_class('StringTableAction', TYPE_SPEC)
