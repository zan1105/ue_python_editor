from __future__ import annotations

from core.scripts.generic_handlers import build_action_class

TYPE_SPEC = {
    "domain": "Audio",
    "family": "Graph",
    "type": "MetaSoundPatch",
    "domain_slug": "audio",
    "family_slug": "graph",
    "type_slug": "meta_sound_patch",
    "asset_class": "MetaSoundPatch",
    "factory_hint": "",
    "parent_class": "",
    "create_strategy": "template_or_existing",
    "notes": []
}

MetaSoundPatchAction = build_action_class('MetaSoundPatchAction', TYPE_SPEC)
