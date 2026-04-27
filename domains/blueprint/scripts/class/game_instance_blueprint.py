from __future__ import annotations

from core.scripts.generic_handlers import build_action_class

TYPE_SPEC = {
    "domain": "Blueprint",
    "family": "Class",
    "type": "GameInstanceBlueprint",
    "domain_slug": "blueprint",
    "family_slug": "class",
    "type_slug": "game_instance_blueprint",
    "asset_class": "Blueprint",
    "factory_hint": "",
    "parent_class": "GameInstance",
    "create_strategy": "special_blueprint_class",
    "notes": []
}

GameInstanceBlueprintAction = build_action_class('GameInstanceBlueprintAction', TYPE_SPEC)
