from __future__ import annotations

from core.scripts.generic_handlers import build_action_class

TYPE_SPEC = {
    "domain": "Blueprint",
    "family": "Type",
    "type": "BlueprintInterface",
    "domain_slug": "blueprint",
    "family_slug": "type",
    "type_slug": "blueprint_interface",
    "asset_class": "Blueprint",
    "factory_hint": "BlueprintInterfaceFactory",
    "parent_class": "",
    "create_strategy": "special_blueprint_interface",
    "notes": []
}

BlueprintInterfaceAction = build_action_class('BlueprintInterfaceAction', TYPE_SPEC)
