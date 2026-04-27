from __future__ import annotations

from typing import Any, Dict

from core.scripts.runtime import BaseAction, ActionOutcome
from core.scripts import ue_ops


TYPE_SPEC = {
    "domain": "Material",
    "family": "Surface",
    "type": "MaterialInstance",
    "domain_slug": "material",
    "family_slug": "surface",
    "type_slug": "material_instance",
    "asset_class": "MaterialInstanceConstant",
    "factory_hint": "MaterialInstanceConstantFactoryNew",
    "parent_class": "",
    "create_strategy": "factory_or_template",
    "notes": [],
}


def _run_custom_python(body: str, context: Dict[str, Any], filename: str) -> Any:
    if not str(body or "").strip():
        return None
    ue = ue_ops.require_unreal()
    exec_globals = {
        "__builtins__": __builtins__,
        "unreal": ue,
        "ue_ops": ue_ops,
        "load_asset": ue_ops.load_asset,
        "save_asset": ue_ops.save_asset,
        "set_editor_properties": ue_ops.set_editor_properties,
        "resolve_property_value": ue_ops.resolve_property_value,
    }
    exec_locals = dict(context)
    exec(compile(body, filename, "exec"), exec_globals, exec_locals)
    return exec_locals.get("result")


class MaterialInstanceAction(BaseAction):
    TYPE_SPEC: Dict[str, Any] = TYPE_SPEC

    def validate(self) -> None:
        if "asset_path" not in self.target:
            raise RuntimeError("target.asset_path is required")

    def run(self) -> ActionOutcome:
        spec = dict(self.TYPE_SPEC)
        spec.update(self.strategy or {})
        target = dict(self.target)
        target.setdefault("class_hint", spec.get("asset_class", ""))
        params = self.params or {}
        changed = False

        pre_delete_assets = params.get("delete_assets_before_create", [])
        if pre_delete_assets:
            ue_ops.delete_assets(pre_delete_assets)
            changed = True

        ensure_updates = params.get("ensure_assets", [])
        if ensure_updates:
            ensured_assets = ue_ops.ensure_assets(ensure_updates)
            changed = True
        else:
            ensured_assets = []

        asset, _ = ue_ops.load_or_prepare_asset(target, spec, params)
        changed = True

        ue_ops.set_editor_properties(asset, params.get("set_editor_properties", {}))

        custom_python = str(params.get("custom_python") or "").strip()
        if custom_python:
            _run_custom_python(
                custom_python,
                {
                    "asset": asset,
                    "params": params,
                    "target": target,
                    "strategy": spec,
                },
                f"<{self.action_id}:custom_python>",
            )
            changed = True

        ue_ops.save_asset(asset)

        batch_updates = params.get("batch_set_editor_properties", [])
        if batch_updates:
            batch_assets = ue_ops.batch_set_editor_properties(batch_updates)
            changed = True
        else:
            batch_assets = []

        delete_assets = params.get("delete_assets", [])
        if delete_assets:
            deleted_assets = ue_ops.delete_assets(delete_assets)
            changed = True
        else:
            deleted_assets = []

        out = ActionOutcome.ok(self.action_id)
        out.changed = changed
        if isinstance(target.get("asset_path"), str):
            out.data["asset_path"] = target["asset_path"]
        if ensured_assets:
            out.data["ensured_assets"] = ensured_assets
        if batch_assets:
            out.data["batch_assets"] = batch_assets
        if deleted_assets:
            out.data["deleted_assets"] = deleted_assets
        return out
