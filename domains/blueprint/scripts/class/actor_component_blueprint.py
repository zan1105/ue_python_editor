from __future__ import annotations

from core.scripts.generic_handlers import build_action_class

TYPE_SPEC = {
    "domain": "Blueprint",
    "family": "Class",
    "type": "ActorComponentBlueprint",
    "domain_slug": "blueprint",
    "family_slug": "class",
    "type_slug": "actor_component_blueprint",
    "asset_class": "Blueprint",
    "factory_hint": "",
    "parent_class": "ActorComponent",
    "create_strategy": "special_blueprint_class",
    "notes": []
}

ActorComponentBlueprintAction = build_action_class('ActorComponentBlueprintAction', TYPE_SPEC)
