from __future__ import annotations

from core.scripts.generic_handlers import build_action_class

TYPE_SPEC = {
    "domain": "Data",
    "family": "Curve",
    "type": "CurveLinearColor",
    "domain_slug": "data",
    "family_slug": "curve",
    "type_slug": "curve_linear_color",
    "asset_class": "CurveLinearColor",
    "factory_hint": "CurveLinearColorFactory",
    "parent_class": "",
    "create_strategy": "factory_or_template",
    "notes": []
}

CurveLinearColorAction = build_action_class('CurveLinearColorAction', TYPE_SPEC)
