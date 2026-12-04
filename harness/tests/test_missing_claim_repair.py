import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'judge'))
from repair_missing_claims import repair


class MissingClaimRepairTests(unittest.TestCase):
    def test_preserves_settled_labels_and_remaps_local_ids(self):
        claims = [dict(id=1, text='A', label='contradicted'), dict(id=2, text='B', label=None)]
        seen = []
        def ask(indices):
            seen.append(indices)
            return dict(data=dict(verdicts=[dict(id=1, label='supported')]), error=None)
        repaired = repair(claims, ask)
        self.assertEqual(seen, [[1]])
        self.assertEqual([c['label'] for c in repaired], ['contradicted', 'supported'])

    def test_empty_batch_isolates_claims_without_inventing_a_verdict(self):
        claims = [dict(id=i + 1, text=str(i), label=None) for i in range(2)]
        seen = []
        def ask(indices):
            seen.append(indices)
            verdicts = [dict(id=1, label='supported')] if indices == [0] else []
            return dict(data=dict(verdicts=verdicts), error=None)
        repaired = repair(claims, ask)
        self.assertEqual(seen, [[0, 1], [0], [1]])
        self.assertEqual([c.get('label') for c in repaired], ['supported', None])


if __name__ == '__main__':
    unittest.main()
