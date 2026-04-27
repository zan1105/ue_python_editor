from __future__ import annotations

from core.scripts.generic_handlers import build_action_class

TYPE_SPEC = {
    "domain": "Blueprint",
    "family": "Class",
    "type": "PlayerControllerBlueprint",
    "domain_slug": "blueprint",
    "family_slug": "class",
    "type_slug": "player_controller_blueprint",
    "asset_class": "Blueprint",
    "factory_hint": "",
    "parent_class": "PlayerController",
    "create_strategy": "special_blueprint_class",
    "notes": []
}

PlayerControllerBlueprintAction = build_action_class('PlayerControllerBlueprintAction', TYPE_SPEC)
