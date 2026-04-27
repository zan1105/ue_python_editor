from __future__ import annotations

from core.scripts.generic_handlers import build_action_class

TYPE_SPEC = {
    "domain": "Editor",
    "family": "Utility",
    "type": "Blutility",
    "domain_slug": "editor",
    "family_slug": "utility",
    "type_slug": "blutility",
    "asset_class": "Blueprint",
    "factory_hint": "",
    "parent_class": "GlobalEditorUtilityBase",
    "create_strategy": "special_blueprint_class",
    "notes": []
}

BlutilityAction = build_action_class('BlutilityAction', TYPE_SPEC)
