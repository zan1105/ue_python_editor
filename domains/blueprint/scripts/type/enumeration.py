from __future__ import annotations

from core.scripts.generic_handlers import build_action_class

TYPE_SPEC = {
    "domain": "Blueprint",
    "family": "Type",
    "type": "Enumeration",
    "domain_slug": "blueprint",
    "family_slug": "type",
    "type_slug": "enumeration",
    "asset_class": "UserDefinedEnum",
    "factory_hint": "EnumFactory",
    "parent_class": "",
    "create_strategy": "special_enum",
    "notes": []
}

EnumerationAction = build_action_class('EnumerationAction', TYPE_SPEC)
