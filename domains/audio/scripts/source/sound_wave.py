from __future__ import annotations

from core.scripts.generic_handlers import build_action_class

TYPE_SPEC = {
    "domain": "Audio",
    "family": "Source",
    "type": "SoundWave",
    "domain_slug": "audio",
    "family_slug": "source",
    "type_slug": "sound_wave",
    "asset_class": "SoundWave",
    "factory_hint": "",
    "parent_class": "",
    "create_strategy": "import_or_existing",
    "notes": []
}

SoundWaveAction = build_action_class('SoundWaveAction', TYPE_SPEC)
