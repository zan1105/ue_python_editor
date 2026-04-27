from __future__ import annotations

from core.scripts.generic_handlers import build_action_class

TYPE_SPEC = {
    "domain": "Input",
    "family": "Mapping",
    "type": "InputMappingContext",
    "domain_slug": "input",
    "family_slug": "mapping",
    "type_slug": "input_mapping_context",
    "asset_class": "InputMappingContext",
    "factory_hint": "InputMappingContextFactory",
    "parent_class": "",
    "create_strategy": "special_input_mapping_context",
    "notes": []
}

InputMappingContextAction = build_action_class('InputMappingContextAction', TYPE_SPEC)
