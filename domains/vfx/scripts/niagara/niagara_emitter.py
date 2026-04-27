from __future__ import annotations

from .niagara_support import NiagaraEmitterAction


NiagaraEmitterAction.TYPE_SPEC = {
    "domain": "VFX",
    "family": "Niagara",
    "type": "NiagaraEmitter",
    "domain_slug": "vfx",
    "family_slug": "niagara",
    "type_slug": "niagara_emitter",
    "asset_class": "NiagaraEmitter",
    "factory_hint": "NiagaraEmitterFactoryNew",
    "parent_class": "",
    "create_strategy": "factory_or_template",
    "notes": [],
}
