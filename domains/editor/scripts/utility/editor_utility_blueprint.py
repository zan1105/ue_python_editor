from __future__ import annotations

from core.scripts.generic_handlers import build_action_class

TYPE_SPEC = {
    "domain": "Editor",
    "family": "Utility",
    "type": "EditorUtilityBlueprint",
    "domain_slug": "editor",
    "family_slug": "utility",
    "type_slug": "editor_utility_blueprint",
    "asset_class": "Blueprint",
    "factory_hint": "",
    "parent_class": "GlobalEditorUtilityBase",
    "create_strategy": "special_blueprint_class",
    "notes": []
}

EditorUtilityBlueprintAction = build_action_class('EditorUtilityBlueprintAction', TYPE_SPEC)
