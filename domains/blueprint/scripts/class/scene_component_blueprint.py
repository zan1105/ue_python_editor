from __future__ import annotations

from core.scripts.generic_handlers import build_action_class

TYPE_SPEC = {
    "domain": "Blueprint",
    "family": "Class",
    "type": "SceneComponentBlueprint",
    "domain_slug": "blueprint",
    "family_slug": "class",
    "type_slug": "scene_component_blueprint",
    "asset_class": "Blueprint",
    "factory_hint": "",
    "parent_class": "SceneComponent",
    "create_strategy": "special_blueprint_class",
    "notes": []
}

SceneComponentBlueprintAction = build_action_class('SceneComponentBlueprintAction', TYPE_SPEC)
