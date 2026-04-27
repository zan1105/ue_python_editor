from __future__ import annotations

from core.scripts.generic_handlers import build_action_class

TYPE_SPEC = {
    "domain": "Material",
    "family": "Surface",
    "type": "MaterialParameterCollection",
    "domain_slug": "material",
    "family_slug": "surface",
    "type_slug": "material_parameter_collection",
    "asset_class": "MaterialParameterCollection",
    "factory_hint": "",
    "parent_class": "",
    "create_strategy": "factory_or_template",
    "notes": []
}

MaterialParameterCollectionAction = build_action_class('MaterialParameterCollectionAction', TYPE_SPEC)
