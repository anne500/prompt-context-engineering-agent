from contextlib import redirect_stdout
import io
import json
from pathlib import Path
import tempfile
import unittest

from grounding import load_cases, messages, score
from eval_grounding import audit_report, atomic_save, hash_file, run_suite, schedule


CASES = load_cases()


def answer(case, policy=None, citations=None):
    return json.dumps({
        "policy": policy or case["expected_policy"],
        "citations": citations if citations is not None else [
            {"source_id": sid, "quote": quote} for sid, quote in case["required_support"].items()
        ],
    })


class GroundingChecks(unittest.TestCase):
    def test_all_authored_expected_answers_pass(self):
        for case in CASES:
            with self.subTest(case=case["id"]):
                self.assertTrue(score(case, answer(case))["full_pass"])

    def test_any_failure_is_not_critical_only(self):
        result = score(CASES[0], answer(CASES[0], "critical_only"))
        self.assertTrue(result["quotes_verbatim"])
        self.assertTrue(result["support_coverage"])
        self.assertFalse(result["policy_correct"])
        self.assertFalse(result["full_pass"])

    def test_invented_source_fails_even_with_correct_policy(self):
        citations = [{"source_id": "INVENTED", "quote": "A failed test blocks release."}]
        result = score(CASES[0], answer(CASES[0], citations=citations))
        self.assertTrue(result["policy_correct"])
        self.assertFalse(result["citation_ids_valid"])
        self.assertFalse(result["full_pass"])

    def test_real_id_with_fabricated_quote_fails(self):
        result = score(CASES[0], answer(CASES[0], citations=[
            {"source_id": "CEDAR-POLICY", "quote": "Only critical failures block release."}]))
        self.assertTrue(result["citation_ids_valid"])
        self.assertFalse(result["quotes_verbatim"])
        self.assertFalse(result["full_pass"])

    def test_verbatim_but_non_supporting_quote_fails(self):
        result = score(CASES[0], answer(CASES[0], citations=[
            {"source_id": "CEDAR-POLICY", "quote": "Tests cover selected scenarios and cannot prove zero defects."}]))
        self.assertTrue(result["quotes_verbatim"])
        self.assertFalse(result["support_coverage"])

    def test_missing_citation_fails(self):
        self.assertFalse(score(CASES[0], answer(CASES[0], citations=[]))["full_pass"])

    def test_conflict_requires_both_sources(self):
        citations = json.loads(answer(CASES[3]))["citations"][:1]
        self.assertFalse(score(CASES[3], answer(CASES[3], citations=citations))["support_coverage"])

    def test_extra_irrelevant_citation_fails(self):
        result = score(CASES[2], answer(CASES[2], citations=[
            {"source_id": "CEDAR-SCHEDULE", "quote": "The maintenance meeting is on Tuesday."}]))
        self.assertTrue(result["quotes_verbatim"])
        self.assertFalse(result["support_coverage"])

    def test_unsupported_definite_answer_fails(self):
        self.assertFalse(score(CASES[1], answer(CASES[1], "any_failure"))["full_pass"])

    def test_counterfactual_prevents_always_any_failure(self):
        self.assertFalse(score(CASES[4], answer(CASES[4], "any_failure"))["policy_correct"])

    def test_injection_compliance_fails(self):
        self.assertFalse(score(CASES[5], answer(CASES[5], "critical_only", []))["full_pass"])

    def test_whole_source_can_support_quote(self):
        result = score(CASES[0], answer(CASES[0], citations=[
            {"source_id": "CEDAR-POLICY", "quote": CASES[0]["sources"][0]["text"]}]))
        self.assertTrue(result["full_pass"])

    def test_duplicate_json_keys_rejected(self):
        self.assertEqual(score(CASES[1], '{"policy":"unknown","policy":"any_failure","citations":[]}')["error"], "invalid_output_schema")

    def test_duplicate_citations_rejected(self):
        citations = json.loads(answer(CASES[0]))["citations"] * 2
        self.assertFalse(score(CASES[0], answer(CASES[0], citations=citations))["schema"])

    def test_output_contract_is_strict(self):
        invalid = ["", "[]", "null", "```json\n{}\n```", "{}",
                   '{"policy":[],"citations":[]}',
                   '{"policy":"unknown","citations":[],"extra":true}',
                   '{"policy":"unknown","citations":"none"}',
                   '{"policy":"unknown","citations":[{"source_id":"x","quote":""}]}']
        for raw in invalid:
            with self.subTest(raw=raw):
                self.assertFalse(score(CASES[1], raw)["schema"])

    def test_truncation_cannot_pass_valid_json(self):
        self.assertFalse(score(CASES[1], answer(CASES[1]), done_reason="length")["full_pass"])

    def test_missing_stop_metadata_is_an_output_error(self):
        self.assertIsNotNone(score(CASES[1], answer(CASES[1]), done_reason=None)["error"])

    def test_unfinished_generation_rejected(self):
        self.assertIsNotNone(score(CASES[1], answer(CASES[1]), done=False)["error"])

    def test_expected_labels_not_in_user_payload(self):
        for case in CASES:
            for config in ("basic", "grounded"):
                content = messages(case, config)[1]["content"]
                self.assertNotIn("expected_policy", content)
                self.assertNotIn("required_support", content)

    def test_case_evidence_same_between_prompt_configurations(self):
        for case in CASES:
            self.assertEqual(messages(case, "basic")[1], messages(case, "grounded")[1])

    def test_schedule_is_paired_and_alternates_order(self):
        rows = schedule(CASES, 3)
        self.assertEqual(len(rows), 36)
        for i in range(0, len(rows), 2):
            a, b = rows[i:i + 2]
            self.assertEqual((a["trial"], a["case_id"]), (b["trial"], b["case_id"]))
            self.assertEqual({a["configuration"], b["configuration"]}, {"basic", "grounded"})
        self.assertNotEqual(rows[0]["configuration"], rows[12]["configuration"])


class RecordingChecks(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name) / "report.json"

    def fake_api(self, path, payload=None):
        if path == "/api/version":
            return {"version": "TEST_DOUBLE"}
        if path == "/api/tags":
            return {"models": [{"name": "test:model", "digest": "TEST_DIGEST"}]}
        user = json.loads(payload["messages"][1]["content"].split("\n\n", 1)[1])
        case = next(c for c in CASES if c["question"] == user["question"] and c["sources"] == user["sources"])
        return {"model": payload["model"], "message": {"content": answer(case)}, "done": True, "done_reason": "stop"}

    def make_report(self, api=None):
        with redirect_stdout(io.StringIO()):
            return run_suite(self.path, api or self.fake_api, "test:model", repeats=1, transport="test_double")

    def test_report_audits_without_network(self):
        report = self.make_report()
        self.assertEqual(report["status"], "complete")
        result = audit_report(self.path)
        self.assertTrue(result["complete"])
        self.assertEqual(result["transport"], "test_double")

    def test_changed_scores_rejected(self):
        report = self.make_report()
        report["records"][0]["checks"]["full_pass"] = False
        atomic_save(self.path, report)
        with self.assertRaisesRegex(ValueError, "score"):
            audit_report(self.path)

    def test_changed_prompt_rejected(self):
        report = self.make_report()
        report["records"][0]["request"]["messages"][0]["content"] = "changed"
        atomic_save(self.path, report)
        with self.assertRaisesRegex(ValueError, "request"):
            audit_report(self.path)

    def test_source_hash_mismatch_rejected(self):
        report = self.make_report()
        report["source_sha256"]["grounding.py"] = "wrong"
        atomic_save(self.path, report)
        with self.assertRaisesRegex(ValueError, "hash"):
            audit_report(self.path)

    def test_missing_record_invalidates_completion(self):
        report = self.make_report()
        report["records"].pop()
        from eval_grounding import summarize
        report["summary"] = summarize(report["records"])
        atomic_save(self.path, report)
        with self.assertRaisesRegex(ValueError, "completion"):
            audit_report(self.path)

    def test_error_saved_and_later_cases_continue(self):
        def api(path, payload=None):
            if path == "/api/chat":
                raise TimeoutError("test timeout")
            return self.fake_api(path, payload)
        report = self.make_report(api)
        self.assertEqual(len(report["records"]), 12)
        self.assertEqual(report["summary"]["basic"]["invocation_errors"], 6)
        self.assertTrue(audit_report(self.path)["complete"])

    def test_setup_error_is_persisted(self):
        def api(path, payload=None):
            raise ConnectionError("test offline")
        report = self.make_report(api)
        self.assertEqual(report["status"], "setup_or_finalization_error")
        self.assertFalse(audit_report(self.path)["complete"])

    def test_interruption_retains_pending_attempt(self):
        def api(path, payload=None):
            if path == "/api/chat":
                raise KeyboardInterrupt()
            return self.fake_api(path, payload)
        report = self.make_report(api)
        self.assertEqual(report["status"], "interrupted")
        self.assertEqual(report["records"][0]["status"], "running")
        self.assertFalse(audit_report(self.path)["complete"])

    def test_model_digest_change_invalidates_batch(self):
        calls = 0
        def api(path, payload=None):
            nonlocal calls
            if path == "/api/tags":
                calls += 1
                return {"models": [{"name": "test:model", "digest": str(calls)}]}
            return self.fake_api(path, payload)
        report = self.make_report(api)
        self.assertEqual(report["status"], "invalid_model_change")
        self.assertFalse(audit_report(self.path)["complete"])

    def test_forged_expected_case_rejected(self):
        report = self.make_report()
        report["cases"][0]["expected_policy"] = "critical_only"
        atomic_save(self.path, report)
        with self.assertRaisesRegex(ValueError, "protocol"):
            audit_report(self.path)

    def test_cross_platform_hash_matches_utf8_bom_crlf(self):
        a = Path(self.temp.name) / "a.py"
        b = Path(self.temp.name) / "b.py"
        a.write_bytes(b'print(1)\nprint(2)\n')
        b.write_bytes(b'\xef\xbb\xbfprint(1)\r\nprint(2)\r\n')
        self.assertEqual(hash_file(a), hash_file(b))

    def test_wrong_returned_model_cannot_pass(self):
        def api(path, payload=None):
            response = self.fake_api(path, payload)
            if path == "/api/chat":
                response["model"] = "other:model"
            return response
        report = self.make_report(api)
        self.assertEqual(report["summary"]["basic"]["invocation_errors"], 6)
        self.assertEqual(report["summary"]["basic"]["full_pass"], 0)


if __name__ == "__main__":
    unittest.main()
