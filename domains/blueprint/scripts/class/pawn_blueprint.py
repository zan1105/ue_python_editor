from __future__ import annotations

from core.scripts.generic_handlers import build_action_class

TYPE_SPEC = {
    "domain": "Blueprint",
    "family": "Class",
    "type": "PawnBlueprint",
    "domain_slug": "blueprint",
    "family_slug": "class",
    "type_slug": "pawn_blueprint",
    "asset_class": "Blueprint",
    "factory_hint": "",
    "parent_class": "Pawn",
    "create_strategy": "special_blueprint_class",
    "notes": []
}

PawnBlueprintAction = build_action_class('PawnBlueprintAction', TYPE_SPEC)
