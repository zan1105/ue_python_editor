from __future__ import annotations

from core.scripts.generic_handlers import build_action_class

TYPE_SPEC = {
    "domain": "Animation",
    "family": "Blend",
    "type": "AimOffset1D",
    "domain_slug": "animation",
    "family_slug": "blend",
    "type_slug": "aim_offset_1_d",
    "asset_class": "AimOffsetBlendSpace1D",
    "factory_hint": "AimOffsetBlendSpaceFactory1D",
    "parent_class": "",
    "create_strategy": "template_or_existing",
    "notes": []
}

AimOffset1DAction = build_action_class('AimOffset1DAction', TYPE_SPEC)
