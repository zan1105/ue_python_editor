from __future__ import annotations

from core.scripts.generic_handlers import build_action_class

TYPE_SPEC = {
    "domain": "Blueprint",
    "family": "Class",
    "type": "GameStateBlueprint",
    "domain_slug": "blueprint",
    "family_slug": "class",
    "type_slug": "game_state_blueprint",
    "asset_class": "Blueprint",
    "factory_hint": "",
    "parent_class": "GameStateBase",
    "create_strategy": "special_blueprint_class",
    "notes": []
}

GameStateBlueprintAction = build_action_class('GameStateBlueprintAction', TYPE_SPEC)
