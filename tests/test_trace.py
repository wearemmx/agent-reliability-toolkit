import json
import unittest

from agent_reliability import RunTrace, evaluate_run


class TraceTests(unittest.TestCase):
    def test_trace_serializes_without_raw_payloads(self):
        trace = RunTrace("run-1")
        trace.record("plan", "succeeded", input_data={"prompt": "private"}, output_data={"steps": 2})
        encoded = trace.to_json()
        self.assertNotIn("private", encoded)
        parsed = json.loads(encoded)
        self.assertEqual(parsed["steps"][0]["name"], "plan")
        self.assertEqual(len(parsed["steps"][0]["input_digest"]), 64)

    def test_evaluation_passes_for_complete_successful_run(self):
        trace = RunTrace("run-2")
        trace.record("plan", "succeeded")
        trace.record("execute", "succeeded")
        report = evaluate_run(trace, required_steps=["plan", "execute"])
        self.assertTrue(report.passed)

    def test_evaluation_fails_when_required_step_missing(self):
        trace = RunTrace("run-3")
        trace.record("plan", "succeeded")
        report = evaluate_run(trace, required_steps=["plan", "verify"])
        self.assertFalse(report.passed)
        self.assertFalse(report.checks[0].passed)

    def test_evaluation_fails_on_failed_step(self):
        trace = RunTrace("run-4")
        trace.record("tool", "failed", error=RuntimeError("secret detail"))
        report = evaluate_run(trace, require_terminal_success=False)
        self.assertFalse(report.passed)
        self.assertEqual(trace.steps[0].error_type, "RuntimeError")

    def test_empty_trace_does_not_pass_terminal_check(self):
        report = evaluate_run(RunTrace("run-5"))
        self.assertFalse(report.passed)


if __name__ == "__main__":
    unittest.main()
