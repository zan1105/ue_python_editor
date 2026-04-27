from __future__ import annotations

from core.scripts.generic_handlers import build_action_class

TYPE_SPEC = {
    "domain": "Input",
    "family": "Config",
    "type": "PlayerMappableInputConfig",
    "domain_slug": "input",
    "family_slug": "config",
    "type_slug": "player_mappable_input_config",
    "asset_class": "PlayerMappableInputConfig",
    "factory_hint": "PlayerMappableInputConfigFactory",
    "parent_class": "",
    "create_strategy": "factory_or_template",
    "notes": []
}

PlayerMappableInputConfigAction = build_action_class('PlayerMappableInputConfigAction', TYPE_SPEC)
