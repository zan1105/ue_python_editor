from __future__ import annotations

from core.scripts.generic_handlers import build_action_class

TYPE_SPEC = {
    "domain": "Data",
    "family": "Localization",
    "type": "LocalizationTarget",
    "domain_slug": "data",
    "family_slug": "localization",
    "type_slug": "localization_target",
    "asset_class": "LocalizationTarget",
    "factory_hint": "",
    "parent_class": "",
    "create_strategy": "template_or_existing",
    "notes": []
}

LocalizationTargetAction = build_action_class('LocalizationTargetAction', TYPE_SPEC)
