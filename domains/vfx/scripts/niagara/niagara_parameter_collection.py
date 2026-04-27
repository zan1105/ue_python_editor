from __future__ import annotations

from core.scripts.generic_handlers import build_action_class

TYPE_SPEC = {
    "domain": "VFX",
    "family": "Niagara",
    "type": "NiagaraParameterCollection",
    "domain_slug": "vfx",
    "family_slug": "niagara",
    "type_slug": "niagara_parameter_collection",
    "asset_class": "NiagaraParameterCollection",
    "factory_hint": "NiagaraParameterCollectionFactoryNew",
    "parent_class": "",
    "create_strategy": "factory_or_template",
    "notes": []
}

NiagaraParameterCollectionAction = build_action_class('NiagaraParameterCollectionAction', TYPE_SPEC)
