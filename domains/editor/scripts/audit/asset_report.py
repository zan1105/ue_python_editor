from __future__ import annotations

from core.scripts.runtime import BaseAction, ActionOutcome
from core.scripts import ue_ops


class AssetReportAction(BaseAction):
    def validate(self) -> None:
        reports = self.params.get('reports', [])
        if not isinstance(reports, list) or not reports:
            raise RuntimeError('params.reports must be a non-empty list')

    def run(self) -> ActionOutcome:
        report_outputs = ue_ops.generate_asset_reports(self.params.get('reports', []))
        out = ActionOutcome.ok(self.action_id)
        out.changed = False
        out.data['report_outputs'] = report_outputs
        return out
