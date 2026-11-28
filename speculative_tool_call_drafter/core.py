"""Predicts tool-call JSON prefixes and evaluates speculative token acceptance."""
import json
from collections import Counter, defaultdict
from dataclasses import dataclass
from typing import Any, Dict, List


@dataclass
class DraftEvaluation:
    tool_name: str
    draft_prefix: str
    accepted_chars: int
    total_draft_chars: int
    acceptance_ratio: float


class SpeculativeToolDrafter:
    """Drafts deterministic JSON tool-call prefixes from schemas and call history."""

    def __init__(self):
        self._recent_values: Dict[str, Dict[str, Counter]] = defaultdict(lambda: defaultdict(Counter))

    def observe_call(self, tool_name: str, arguments: Dict[str, Any]) -> None:
        for k, v in arguments.items():
            if isinstance(v, (str, bool, int)):
                self._recent_values[tool_name][k][json.dumps(v)] += 1

    def draft_json_prefix(self, tool_name: str, schema: Dict[str, Any], include_cached_first_val: bool = True) -> str:
        props = schema.get("properties") or {}
        required = list(schema.get("required") or [])
        ordered_keys = required + [k for k in props.keys() if k not in required]
        if not ordered_keys:
            return '{"name": ' + json.dumps(tool_name) + ', "arguments": {'

        first_key = ordered_keys[0]
        prefix = '{"name": ' + json.dumps(tool_name) + ', "arguments": {' + json.dumps(first_key) + ": "
        if include_cached_first_val and self._recent_values[tool_name][first_key]:
            most_common_val, _ = self._recent_values[tool_name][first_key].most_common(1)[0]
            prefix += most_common_val
            if len(ordered_keys) > 1:
                prefix += ", " + json.dumps(ordered_keys[1]) + ": "
        return prefix

    @staticmethod
    def verify_draft(draft_prefix: str, target_output: str, tool_name: str = "") -> DraftEvaluation:
        accepted = 0
        limit = min(len(draft_prefix), len(target_output))
        while accepted < limit and draft_prefix[accepted] == target_output[accepted]:
            accepted += 1
        ratio = round(accepted / max(1, len(draft_prefix)), 4)
        return DraftEvaluation(
            tool_name=tool_name,
            draft_prefix=draft_prefix,
            accepted_chars=accepted,
            total_draft_chars=len(draft_prefix),
            acceptance_ratio=ratio,
        )
