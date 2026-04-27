from __future__ import annotations

from core.scripts.generic_handlers import build_action_class

TYPE_SPEC = {
    "domain": "Animation",
    "family": "Sequence",
    "type": "AnimationStreamable",
    "domain_slug": "animation",
    "family_slug": "sequence",
    "type_slug": "animation_streamable",
    "asset_class": "AnimStreamable",
    "factory_hint": "AnimStreamableFactory",
    "parent_class": "",
    "create_strategy": "import_or_existing",
    "notes": []
}

AnimationStreamableAction = build_action_class('AnimationStreamableAction', TYPE_SPEC)
