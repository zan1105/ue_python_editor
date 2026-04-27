from __future__ import annotations

from core.scripts.generic_handlers import build_action_class

TYPE_SPEC = {
    "domain": "Blueprint",
    "family": "Class",
    "type": "CharacterBlueprint",
    "domain_slug": "blueprint",
    "family_slug": "class",
    "type_slug": "character_blueprint",
    "asset_class": "Blueprint",
    "factory_hint": "",
    "parent_class": "Character",
    "create_strategy": "special_blueprint_class",
    "notes": []
}

CharacterBlueprintAction = build_action_class('CharacterBlueprintAction', TYPE_SPEC)
