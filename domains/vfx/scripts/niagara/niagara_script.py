from __future__ import annotations

from core.scripts.generic_handlers import build_action_class

TYPE_SPEC = {
    "domain": "VFX",
    "family": "Niagara",
    "type": "NiagaraScript",
    "domain_slug": "vfx",
    "family_slug": "niagara",
    "type_slug": "niagara_script",
    "asset_class": "NiagaraScript",
    "factory_hint": "NiagaraScriptFactoryNew",
    "parent_class": "",
    "create_strategy": "factory_or_template",
    "notes": []
}

NiagaraScriptAction = build_action_class('NiagaraScriptAction', TYPE_SPEC)
