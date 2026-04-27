from __future__ import annotations

from core.scripts.generic_handlers import build_action_class

TYPE_SPEC = {
    "domain": "Editor",
    "family": "Automation",
    "type": "AutomationTestAsset",
    "domain_slug": "editor",
    "family_slug": "automation",
    "type_slug": "automation_test_asset",
    "asset_class": "AutomationTestAsset",
    "factory_hint": "",
    "parent_class": "",
    "create_strategy": "template_or_existing",
    "notes": []
}

AutomationTestAssetAction = build_action_class('AutomationTestAssetAction', TYPE_SPEC)
