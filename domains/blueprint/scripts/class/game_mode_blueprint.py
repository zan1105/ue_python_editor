from __future__ import annotations

from core.scripts.generic_handlers import build_action_class

TYPE_SPEC = {
    "domain": "Blueprint",
    "family": "Class",
    "type": "GameModeBlueprint",
    "domain_slug": "blueprint",
    "family_slug": "class",
    "type_slug": "game_mode_blueprint",
    "asset_class": "Blueprint",
    "factory_hint": "",
    "parent_class": "GameModeBase",
    "create_strategy": "special_blueprint_class",
    "notes": []
}

GameModeBlueprintAction = build_action_class('GameModeBlueprintAction', TYPE_SPEC)
