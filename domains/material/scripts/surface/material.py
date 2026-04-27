from __future__ import annotations

from typing import Any, Dict

from core.scripts.generic_handlers import GenericAssetAction
from core.scripts import ue_ops

TYPE_SPEC = {
    "domain": "Material",
    "family": "Surface",
    "type": "Material",
    "domain_slug": "material",
    "family_slug": "surface",
    "type_slug": "material",
    "asset_class": "Material",
    "factory_hint": "",
    "parent_class": "",
    "create_strategy": "factory_or_template",
    "notes": []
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


class MaterialAction(GenericAssetAction):
    TYPE_SPEC: Dict[str, Any] = TYPE_SPEC

    def run(self):
        out = super().run()
        params = self.params or {}
        custom_python = str(params.get("custom_python") or "").strip()
        if not custom_python:
            return out

        asset_path = str((self.target or {}).get("asset_path") or "").strip()
        asset = ue_ops.load_asset(asset_path) if asset_path else None
        if asset is None:
            raise RuntimeError(f"Failed to load material for custom_python: {asset_path}")
        _run_custom_python(
            custom_python,
            {
                "asset": asset,
                "params": params,
                "target": self.target,
                "strategy": self.strategy,
            },
            f"<{self.action_id}:custom_python>",
        )
        ue_ops.save_asset(asset)
        out.changed = True
        out.data["custom_python"] = True
        return out
