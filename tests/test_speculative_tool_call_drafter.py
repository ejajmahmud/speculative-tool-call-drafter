import unittest
from speculative_tool_call_drafter import SpeculativeToolDrafter


class TestSpeculativeToolCallDrafter(unittest.TestCase):
    def test_draft_and_prefix_verification(self):
        d = SpeculativeToolDrafter()
        d.observe_call("sql_query", {"db": "prod_ro", "sql": "SELECT 1"})
        d.observe_call("sql_query", {"db": "prod_ro", "sql": "SELECT 2"})
        schema = {"properties": {"db": {}, "sql": {}}, "required": ["db", "sql"]}
        draft = d.draft_json_prefix("sql_query", schema)
        target = '{"name": "sql_query", "arguments": {"db": "prod_ro", "sql": "SELECT 3"}}'
        ev = d.verify_draft(draft, target, tool_name="sql_query")
        self.assertEqual(ev.acceptance_ratio, 1.0)
        self.assertEqual(ev.accepted_chars, len(draft))


if __name__ == "__main__":
    unittest.main()
