"""CLI for Speculative Tool-Call Drafter."""
import argparse
import json
from .core import SpeculativeToolDrafter


def main():
    parser = argparse.ArgumentParser(description="Generate and verify speculative tool-call JSON drafts")
    parser.add_argument("--tool", default="run_tests")
    args = parser.parse_args()

    d = SpeculativeToolDrafter()
    d.observe_call(args.tool, {"suite": "unit", "verbose": True})
    draft = d.draft_json_prefix(args.tool, {"properties": {"suite": {}, "verbose": {}}, "required": ["suite", "verbose"]})
    target = '{"name": "' + args.tool + '", "arguments": {"suite": "unit", "verbose": false}}'
    ev = d.verify_draft(draft, target, tool_name=args.tool)
    print(json.dumps({"draft": draft, "accepted_chars": ev.accepted_chars, "ratio": ev.acceptance_ratio}, indent=2))


if __name__ == "__main__":
    main()
