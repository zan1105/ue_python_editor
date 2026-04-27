from __future__ import annotations

from core.scripts.generic_handlers import build_action_class

TYPE_SPEC = {
    "domain": "Blueprint",
    "family": "Class",
    "type": "PlayerStateBlueprint",
    "domain_slug": "blueprint",
    "family_slug": "class",
    "type_slug": "player_state_blueprint",
    "asset_class": "Blueprint",
    "factory_hint": "",
    "parent_class": "PlayerState",
    "create_strategy": "special_blueprint_class",
    "notes": []
}

PlayerStateBlueprintAction = build_action_class('PlayerStateBlueprintAction', TYPE_SPEC)
