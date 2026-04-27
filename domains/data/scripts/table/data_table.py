from __future__ import annotations

from core.scripts.generic_handlers import build_action_class

TYPE_SPEC = {
    "domain": "Data",
    "family": "Table",
    "type": "DataTable",
    "domain_slug": "data",
    "family_slug": "table",
    "type_slug": "data_table",
    "asset_class": "DataTable",
    "factory_hint": "DataTableFactory",
    "parent_class": "",
    "create_strategy": "special_data_table",
    "notes": []
}

DataTableAction = build_action_class('DataTableAction', TYPE_SPEC)
