from __future__ import annotations

from core.scripts.generic_handlers import build_action_class

TYPE_SPEC = {
    "domain": "Blueprint",
    "family": "Class",
    "type": "HUDBlueprint",
    "domain_slug": "blueprint",
    "family_slug": "class",
    "type_slug": "hud_blueprint",
    "asset_class": "Blueprint",
    "factory_hint": "",
    "parent_class": "HUD",
    "create_strategy": "special_blueprint_class",
    "notes": []
}

HudBlueprintAction = build_action_class('HudBlueprintAction', TYPE_SPEC)
