from __future__ import annotations

from core.scripts.generic_handlers import build_action_class

TYPE_SPEC = {
    "domain": "Physics",
    "family": "Cloth",
    "type": "ClothConfig",
    "domain_slug": "physics",
    "family_slug": "cloth",
    "type_slug": "cloth_config",
    "asset_class": "ClothConfig",
    "factory_hint": "",
    "parent_class": "",
    "create_strategy": "template_or_existing",
    "notes": []
}

ClothConfigAction = build_action_class('ClothConfigAction', TYPE_SPEC)
