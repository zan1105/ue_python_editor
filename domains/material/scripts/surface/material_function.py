from __future__ import annotations

from core.scripts.generic_handlers import build_action_class

TYPE_SPEC = {
    "domain": "Material",
    "family": "Surface",
    "type": "MaterialFunction",
    "domain_slug": "material",
    "family_slug": "surface",
    "type_slug": "material_function",
    "asset_class": "MaterialFunction",
    "factory_hint": "",
    "parent_class": "",
    "create_strategy": "factory_or_template",
    "notes": []
}

MaterialFunctionAction = build_action_class('MaterialFunctionAction', TYPE_SPEC)
