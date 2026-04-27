from __future__ import annotations

from core.scripts.generic_handlers import build_action_class

TYPE_SPEC = {
    "domain": "Animation",
    "family": "Blend",
    "type": "BlendSpace1D",
    "domain_slug": "animation",
    "family_slug": "blend",
    "type_slug": "blend_space_1_d",
    "asset_class": "BlendSpace1D",
    "factory_hint": "BlendSpaceFactory1D",
    "parent_class": "",
    "create_strategy": "template_or_existing",
    "notes": []
}

BlendSpace1DAction = build_action_class('BlendSpace1DAction', TYPE_SPEC)
