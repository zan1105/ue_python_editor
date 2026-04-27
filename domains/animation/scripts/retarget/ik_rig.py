from __future__ import annotations

from core.scripts.generic_handlers import build_action_class

TYPE_SPEC = {
    "domain": "Animation",
    "family": "Retarget",
    "type": "IKRig",
    "domain_slug": "animation",
    "family_slug": "retarget",
    "type_slug": "ik_rig",
    "asset_class": "IKRigDefinition",
    "factory_hint": "IKRigDefinitionFactory",
    "parent_class": "",
    "create_strategy": "template_or_existing",
    "notes": []
}

IkRigAction = build_action_class('IkRigAction', TYPE_SPEC)
