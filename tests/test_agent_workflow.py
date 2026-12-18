import unittest

from examples.research_agent import run_research_agent


class AgentWorkflowIntegrationTests(unittest.TestCase):
    def test_successful_injected_tool_workflow_is_recorded_and_passes(self):
        calls = []

        def fake_search(query):
            calls.append(query)
            return ["source one", "source two"]

        result = run_research_agent("test query", fake_search)

        self.assertEqual(calls, ["test query"])
        self.assertEqual(result.answer, "- source one\n- source two")
        self.assertTrue(result.report.passed)
        self.assertEqual(
            [step.name for step in result.trace.steps],
            ["plan", "plan", "search", "search", "summarize", "summarize"],
        )
        self.assertEqual(
            [step.status for step in result.trace.steps],
            ["started", "succeeded", "started", "succeeded", "started", "succeeded"],
        )
        self.assertEqual(result.trace.lifecycle_issues(), ())

    def test_tool_exception_is_recorded_and_run_fails(self):
        def broken_search(_query):
            raise TimeoutError("simulated tool timeout")

        result = run_research_agent("test query", broken_search)

        self.assertFalse(result.report.passed)
        self.assertEqual(result.trace.steps[-1].name, "search")
        self.assertEqual(result.trace.steps[-1].status, "failed")
        self.assertEqual(result.trace.steps[-1].error_type, "TimeoutError")
        self.assertEqual(result.trace.lifecycle_issues(), ())
        self.assertNotIn("simulated tool timeout", result.trace.to_json())


if __name__ == "__main__":
    unittest.main()
