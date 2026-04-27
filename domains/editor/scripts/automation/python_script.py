from __future__ import annotations

from core.scripts.generic_handlers import build_action_class

TYPE_SPEC = {
    "domain": "Editor",
    "family": "Automation",
    "type": "PythonScript",
    "domain_slug": "editor",
    "family_slug": "automation",
    "type_slug": "python_script",
    "asset_class": "PythonScriptFile",
    "factory_hint": "",
    "parent_class": "",
    "create_strategy": "special_external_file",
    "notes": []
}

PythonScriptAction = build_action_class('PythonScriptAction', TYPE_SPEC)
