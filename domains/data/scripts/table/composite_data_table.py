from __future__ import annotations

from core.scripts.generic_handlers import build_action_class

TYPE_SPEC = {
    "domain": "Data",
    "family": "Table",
    "type": "CompositeDataTable",
    "domain_slug": "data",
    "family_slug": "table",
    "type_slug": "composite_data_table",
    "asset_class": "CompositeDataTable",
    "factory_hint": "CompositeDataTableFactory",
    "parent_class": "",
    "create_strategy": "special_data_table",
    "notes": []
}

CompositeDataTableAction = build_action_class('CompositeDataTableAction', TYPE_SPEC)
