from __future__ import annotations

from core.scripts.generic_handlers import build_action_class

TYPE_SPEC = {
    "domain": "Editor",
    "family": "Automation",
    "type": "ToolMenuProfile",
    "domain_slug": "editor",
    "family_slug": "automation",
    "type_slug": "tool_menu_profile",
    "asset_class": "ToolMenuProfile",
    "factory_hint": "",
    "parent_class": "",
    "create_strategy": "template_or_existing",
    "notes": []
}

ToolMenuProfileAction = build_action_class('ToolMenuProfileAction', TYPE_SPEC)
