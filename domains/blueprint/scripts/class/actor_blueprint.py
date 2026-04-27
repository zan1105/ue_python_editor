from __future__ import annotations

from core.scripts.generic_handlers import build_action_class

TYPE_SPEC = {
    "domain": "Blueprint",
    "family": "Class",
    "type": "ActorBlueprint",
    "domain_slug": "blueprint",
    "family_slug": "class",
    "type_slug": "actor_blueprint",
    "asset_class": "Blueprint",
    "factory_hint": "",
    "parent_class": "Actor",
    "create_strategy": "special_blueprint_class",
    "notes": []
}

ActorBlueprintAction = build_action_class('ActorBlueprintAction', TYPE_SPEC)
