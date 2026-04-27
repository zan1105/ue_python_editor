from __future__ import annotations

from core.scripts.generic_handlers import build_action_class

TYPE_SPEC = {
    "domain": "Input",
    "family": "Action",
    "type": "InputAction",
    "domain_slug": "input",
    "family_slug": "action",
    "type_slug": "input_action",
    "asset_class": "InputAction",
    "factory_hint": "InputActionFactory",
    "parent_class": "",
    "create_strategy": "factory_or_template",
    "notes": []
}

InputActionAction = build_action_class('InputActionAction', TYPE_SPEC)
