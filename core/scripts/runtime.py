from __future__ import annotations

import importlib
import json
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional

try:
    import unreal  # type: ignore
except Exception:
    unreal = None


@dataclass
class ActionOutcome:
    action_id: str
    success: bool
    changed: bool = False
    messages: List[str] = field(default_factory=list)
    data: Dict[str, Any] = field(default_factory=dict)

    @classmethod
    def ok(cls, action_id: str) -> "ActionOutcome":
        return cls(action_id=action_id, success=True)

    @classmethod
    def fail(cls, action_id: str, message: str) -> "ActionOutcome":
        return cls(action_id=action_id, success=False, messages=[message])


class TaskContext:
    def __init__(self, plan: Dict[str, Any]):
        self.plan = plan
        self.meta = plan.get('meta', {})
        self.ue = plan.get('ue', {})
        self.results: List[ActionOutcome] = []

    def log(self, msg: str) -> None:
        if unreal is not None:
            unreal.log(f"[UEPY-FRAMEWORK] {msg}")
        else:
            print(f"[UEPY-FRAMEWORK] {msg}")

    def error(self, msg: str) -> None:
        if unreal is not None:
            unreal.log_error(f"[UEPY-FRAMEWORK] {msg}")
        else:
            print(f"[UEPY-FRAMEWORK][ERROR] {msg}")


class BaseAction:
    TYPE_SPEC: Dict[str, Any] = {}

    def __init__(self, ctx: TaskContext, operation: Dict[str, Any]):
        self.ctx = ctx
        self.operation = operation
        self.meta = operation.get('meta', {})
        self.params = operation.get('params', {})
        self.target = operation.get('target', {})
        self.strategy = operation.get('strategy', {})
        self.action_id = self.meta.get('operation_id', 'OP_UNKNOWN')

    def validate(self) -> None:
        pass

    def run(self) -> ActionOutcome:
        raise NotImplementedError


def load_json(path: str) -> Dict[str, Any]:
    with open(path, 'r', encoding='utf-8') as f:
        return json.load(f)


def import_action(module_name: str, class_name: str):
    module = importlib.import_module(module_name)
    return getattr(module, class_name)


def run_plan(plan: Dict[str, Any]) -> Dict[str, Any]:
    ctx = TaskContext(plan)
    ctx.log(f"Running merged task: {ctx.meta.get('task_name', 'unnamed_task')}")
    for group in plan.get('groups', []):
        for op in group.get('operations', []):
            handler = op['handler']
            cls = import_action(handler['module'], handler['class'])
            action: BaseAction = cls(ctx, op)
            try:
                action.validate()
                outcome = action.run()
            except Exception as exc:
                outcome = ActionOutcome.fail(action.action_id, str(exc))
                ctx.error(f"Action failed: {action.action_id}: {exc}")
            ctx.results.append(outcome)
    summary = {
        'task_name': ctx.meta.get('task_name', ''),
        'total_operations': len(ctx.results),
        'success_operations': sum(1 for x in ctx.results if x.success),
        'failed_operations': sum(1 for x in ctx.results if not x.success),
        'changed_operations': sum(1 for x in ctx.results if x.changed),
        'results': [
            {'operation_id': r.action_id, 'success': r.success, 'changed': r.changed, 'messages': list(r.messages), 'data': dict(r.data)}
            for r in ctx.results
        ],
    }
    return summary


def run_plan_file(plan_path: str, summary_output: Optional[str] = None) -> Dict[str, Any]:
    plan = load_json(plan_path)
    summary = run_plan(plan)
    if summary_output:
        with open(summary_output, 'w', encoding='utf-8') as f:
            json.dump(summary, f, ensure_ascii=False, indent=2)
    return summary
