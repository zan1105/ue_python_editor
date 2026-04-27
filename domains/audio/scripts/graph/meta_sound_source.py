from __future__ import annotations

from core.scripts.generic_handlers import build_action_class

TYPE_SPEC = {
    "domain": "Audio",
    "family": "Graph",
    "type": "MetaSoundSource",
    "domain_slug": "audio",
    "family_slug": "graph",
    "type_slug": "meta_sound_source",
    "asset_class": "MetaSoundSource",
    "factory_hint": "",
    "parent_class": "",
    "create_strategy": "template_or_existing",
    "notes": []
}

MetaSoundSourceAction = build_action_class('MetaSoundSourceAction', TYPE_SPEC)
