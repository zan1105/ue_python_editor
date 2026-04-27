from __future__ import annotations

from core.scripts.generic_handlers import build_action_class

TYPE_SPEC = {
    "domain": "Data",
    "family": "Curve",
    "type": "CurveFloat",
    "domain_slug": "data",
    "family_slug": "curve",
    "type_slug": "curve_float",
    "asset_class": "CurveFloat",
    "factory_hint": "CurveFloatFactory",
    "parent_class": "",
    "create_strategy": "factory_or_template",
    "notes": []
}

CurveFloatAction = build_action_class('CurveFloatAction', TYPE_SPEC)
