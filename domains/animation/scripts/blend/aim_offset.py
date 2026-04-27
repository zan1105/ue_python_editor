from __future__ import annotations

from core.scripts.generic_handlers import build_action_class

TYPE_SPEC = {
    "domain": "Animation",
    "family": "Blend",
    "type": "AimOffset",
    "domain_slug": "animation",
    "family_slug": "blend",
    "type_slug": "aim_offset",
    "asset_class": "AimOffsetBlendSpace",
    "factory_hint": "AimOffsetBlendSpaceFactoryNew",
    "parent_class": "",
    "create_strategy": "template_or_existing",
    "notes": []
}

AimOffsetAction = build_action_class('AimOffsetAction', TYPE_SPEC)
