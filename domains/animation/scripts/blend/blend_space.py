from __future__ import annotations

from core.scripts.generic_handlers import build_action_class

TYPE_SPEC = {
    "domain": "Animation",
    "family": "Blend",
    "type": "BlendSpace",
    "domain_slug": "animation",
    "family_slug": "blend",
    "type_slug": "blend_space",
    "asset_class": "BlendSpace",
    "factory_hint": "BlendSpaceFactoryNew",
    "parent_class": "",
    "create_strategy": "template_or_existing",
    "notes": []
}

BlendSpaceAction = build_action_class('BlendSpaceAction', TYPE_SPEC)
