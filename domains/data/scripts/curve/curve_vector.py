from __future__ import annotations

from core.scripts.generic_handlers import build_action_class

TYPE_SPEC = {
    "domain": "Data",
    "family": "Curve",
    "type": "CurveVector",
    "domain_slug": "data",
    "family_slug": "curve",
    "type_slug": "curve_vector",
    "asset_class": "CurveVector",
    "factory_hint": "CurveVectorFactory",
    "parent_class": "",
    "create_strategy": "factory_or_template",
    "notes": []
}

CurveVectorAction = build_action_class('CurveVectorAction', TYPE_SPEC)
