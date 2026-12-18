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

    def test_start_and_finish_step_preserve_start_time(self):
        trace = RunTrace("run-6")
        started = trace.start_step("tool", metadata={"provider": "example"})
        finished = trace.finish_step("tool", "succeeded", output_data={"ok": True})
        self.assertEqual(started.started_at, finished.started_at)
        self.assertIsNone(started.finished_at)
        self.assertIsNotNone(finished.finished_at)
        self.assertEqual(finished.metadata["provider"], "example")
        self.assertEqual(trace.lifecycle_issues(), ())

    def test_unfinished_step_fails_lifecycle_check(self):
        trace = RunTrace("run-7")
        trace.start_step("tool")
        report = evaluate_run(trace, require_terminal_success=False)
        lifecycle = next(check for check in report.checks if check.name == "step_lifecycle_valid")
        self.assertFalse(lifecycle.passed)
        self.assertFalse(report.passed)

    def test_duplicate_active_step_is_rejected_by_helper(self):
        trace = RunTrace("run-8")
        trace.start_step("tool")
        with self.assertRaisesRegex(ValueError, "already active"):
            trace.start_step("tool")

    def test_duplicate_raw_start_is_detected(self):
        trace = RunTrace("run-9")
        trace.record("tool", "started")
        trace.record("tool", "started")
        self.assertTrue(trace.lifecycle_issues())
        self.assertFalse(evaluate_run(trace, require_terminal_success=False).passed)

    def test_finish_requires_an_active_step(self):
        trace = RunTrace("run-10")
        with self.assertRaisesRegex(ValueError, "no active step"):
            trace.finish_step("missing", "succeeded")

    def test_error_is_rejected_for_non_failed_status(self):
        trace = RunTrace("run-12")
        with self.assertRaisesRegex(ValueError, "only be attached to failed"):
            trace.record("plan", "succeeded", error=RuntimeError("unexpected"))

    def test_error_must_be_an_exception_instance(self):
        trace = RunTrace("run-13")
        with self.assertRaisesRegex(TypeError, "exception instance"):
            trace.record("tool", "failed", error="not-an-exception")

    def test_metadata_requires_string_keys_and_values(self):
        trace = RunTrace("run-14")
        with self.assertRaisesRegex(TypeError, "string keys and values"):
            trace.record("tool", "succeeded", metadata={"attempt": 1})

    def test_metadata_requires_a_dictionary(self):
        trace = RunTrace("run-15")
        with self.assertRaisesRegex(TypeError, "metadata must be a dict"):
            trace.record("tool", "succeeded", metadata=[("provider", "demo")])

    def test_legacy_single_record_steps_remain_supported(self):
        trace = RunTrace("run-11")
        trace.record("plan", "succeeded")
        trace.record("execute", "succeeded")
        self.assertTrue(evaluate_run(trace).passed)


if __name__ == "__main__":
    unittest.main()
