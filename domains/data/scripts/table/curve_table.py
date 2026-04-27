from __future__ import annotations

from core.scripts.generic_handlers import build_action_class

TYPE_SPEC = {
    "domain": "Data",
    "family": "Table",
    "type": "CurveTable",
    "domain_slug": "data",
    "family_slug": "table",
    "type_slug": "curve_table",
    "asset_class": "CurveTable",
    "factory_hint": "CurveTableFactory",
    "parent_class": "",
    "create_strategy": "special_data_table",
    "notes": []
}

CurveTableAction = build_action_class('CurveTableAction', TYPE_SPEC)
