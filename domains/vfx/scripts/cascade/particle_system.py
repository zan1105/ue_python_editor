from __future__ import annotations

from core.scripts.generic_handlers import build_action_class

TYPE_SPEC = {
    "domain": "VFX",
    "family": "Cascade",
    "type": "ParticleSystem",
    "domain_slug": "vfx",
    "family_slug": "cascade",
    "type_slug": "particle_system",
    "asset_class": "ParticleSystem",
    "factory_hint": "ParticleSystemFactoryNew",
    "parent_class": "",
    "create_strategy": "factory_or_template",
    "notes": []
}

ParticleSystemAction = build_action_class('ParticleSystemAction', TYPE_SPEC)
