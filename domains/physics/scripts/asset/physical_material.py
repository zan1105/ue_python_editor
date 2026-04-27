from __future__ import annotations

from core.scripts.generic_handlers import build_action_class

TYPE_SPEC = {
    "domain": "Physics",
    "family": "Asset",
    "type": "PhysicalMaterial",
    "domain_slug": "physics",
    "family_slug": "asset",
    "type_slug": "physical_material",
    "asset_class": "PhysicalMaterial",
    "factory_hint": "",
    "parent_class": "",
    "create_strategy": "factory_or_template",
    "notes": []
}

PhysicalMaterialAction = build_action_class('PhysicalMaterialAction', TYPE_SPEC)
