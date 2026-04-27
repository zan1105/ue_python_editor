from __future__ import annotations

from .niagara_support import NiagaraSystemAction


NiagaraSystemAction.TYPE_SPEC = {
    "domain": "VFX",
    "family": "Niagara",
    "type": "NiagaraSystem",
    "domain_slug": "vfx",
    "family_slug": "niagara",
    "type_slug": "niagara_system",
    "asset_class": "NiagaraSystem",
    "factory_hint": "NiagaraSystemFactoryNew",
    "parent_class": "",
    "create_strategy": "factory_or_template",
    "notes": [],
}
