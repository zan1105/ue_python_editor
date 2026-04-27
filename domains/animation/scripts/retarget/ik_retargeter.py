from __future__ import annotations

from core.scripts.generic_handlers import build_action_class

TYPE_SPEC = {
    "domain": "Animation",
    "family": "Retarget",
    "type": "IKRetargeter",
    "domain_slug": "animation",
    "family_slug": "retarget",
    "type_slug": "ik_retargeter",
    "asset_class": "IKRetargeter",
    "factory_hint": "IKRetargetFactory",
    "parent_class": "",
    "create_strategy": "template_or_existing",
    "notes": []
}

IkRetargeterAction = build_action_class('IkRetargeterAction', TYPE_SPEC)
