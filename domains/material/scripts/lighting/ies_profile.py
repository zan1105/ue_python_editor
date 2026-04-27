from __future__ import annotations

from core.scripts.generic_handlers import build_action_class

TYPE_SPEC = {
    "domain": "Material",
    "family": "Lighting",
    "type": "IESProfile",
    "domain_slug": "material",
    "family_slug": "lighting",
    "type_slug": "ies_profile",
    "asset_class": "IESProfile",
    "factory_hint": "",
    "parent_class": "",
    "create_strategy": "factory_or_template",
    "notes": []
}

IesProfileAction = build_action_class('IesProfileAction', TYPE_SPEC)
