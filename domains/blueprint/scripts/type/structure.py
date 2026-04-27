from __future__ import annotations

from core.scripts.generic_handlers import build_action_class

TYPE_SPEC = {
    "domain": "Blueprint",
    "family": "Type",
    "type": "Structure",
    "domain_slug": "blueprint",
    "family_slug": "type",
    "type_slug": "structure",
    "asset_class": "UserDefinedStruct",
    "factory_hint": "StructureFactory",
    "parent_class": "",
    "create_strategy": "special_struct",
    "notes": []
}

StructureAction = build_action_class('StructureAction', TYPE_SPEC)
