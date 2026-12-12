"""Offline checks for evidence routing; these tests make no API calls."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "judge"))
import reference_first_pilot as pilot


def response(verdicts, error=None):
    return {"data": {"verdicts": verdicts}, "error": error,
            "tokens_in": 1, "tokens_out": 1, "tokens_cached": 0}


class ReferenceFirstTests(unittest.TestCase):
    def test_only_evidenced_support_stops_at_reference(self):
        claims = [{"text": x} for x in ["A", "B", "C"]]
        result = response([
            {"id": 1, "label": "supported", "paper_evidence": "exact reference"},
            {"id": 2, "label": "supported", "paper_evidence": "invented quotation"},
            {"id": 3, "label": "contradicted", "paper_evidence": "exact reference"},
        ])
        self.assertEqual(set(pilot.reference_supported(result, claims, "exact reference")), {0})

    def test_missing_reference_claim_goes_to_paper_and_keeps_id(self):
        calls = []
        def ask(name, prompt):
            calls.append((name, prompt))
            if name.startswith("reference"):
                return response([
                    {"id": 1, "label": "supported", "paper_evidence": "A is true"},
                    {"id": 2, "label": "needs_paper"},
                ])
            return response([{"id": 1, "label": "supported", "paper_evidence": "B is true"}])
        final, nref, _ = pilot.verify([{"text": "A"}, {"text": "B"}],
                                      "A is true", "B is true", ask)
        self.assertEqual(nref, 1)
        self.assertEqual([c["id"] for c in final], [1, 2])
        self.assertEqual([c["evidence_source"] for c in final], ["reference", "paper"])
        self.assertIn("1. B", calls[1][1])
        self.assertNotIn("2. B", calls[1][1])

    def test_failed_paper_check_remains_unverified(self):
        def ask(name, prompt):
            return response([], error="truncated")
        final, _, _ = pilot.verify([{"text": "A", "label": "supported",
                                     "paper_evidence": "old evidence"}], "ref", "paper", ask)
        self.assertEqual(final[0]["label"], "unverified")
        self.assertEqual(final[0]["paper_evidence"], "")

    def test_duplicate_verdict_cannot_skip_paper(self):
        result = response([{"id": 1, "label": "supported", "paper_evidence": "A"}] * 2)
        self.assertEqual(pilot.reference_supported(result, [{"text": "A"}], "A"), {})


if __name__ == "__main__":
    unittest.main()
