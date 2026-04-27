from __future__ import annotations

from core.scripts.generic_handlers import build_action_class

TYPE_SPEC = {
    "domain": "Data",
    "family": "Tag",
    "type": "GameplayTagRedirectTable",
    "domain_slug": "data",
    "family_slug": "tag",
    "type_slug": "gameplay_tag_redirect_table",
    "asset_class": "GameplayTagRedirectTable",
    "factory_hint": "",
    "parent_class": "",
    "create_strategy": "special_data_table",
    "notes": []
}

GameplayTagRedirectTableAction = build_action_class('GameplayTagRedirectTableAction', TYPE_SPEC)
