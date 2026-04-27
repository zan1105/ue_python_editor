from __future__ import annotations

from core.scripts.generic_handlers import build_action_class

TYPE_SPEC = {
    "domain": "Data",
    "family": "Tag",
    "type": "GameplayTagTable",
    "domain_slug": "data",
    "family_slug": "tag",
    "type_slug": "gameplay_tag_table",
    "asset_class": "GameplayTagTable",
    "factory_hint": "",
    "parent_class": "",
    "create_strategy": "special_data_table",
    "notes": []
}

GameplayTagTableAction = build_action_class('GameplayTagTableAction', TYPE_SPEC)
