import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from perfbench import journal, locking  # noqa: E402


class LockTests(unittest.TestCase):
    def test_second_lock_is_busy(self):
        with tempfile.TemporaryDirectory() as d:
            with locking.benchmark_lock(d, {"client": "test", "run_id": "r"}):
                with self.assertRaises(locking.BenchmarkBusy):
                    with locking.benchmark_lock(d, {"client": "other", "run_id": "x"}):
                        pass

    def test_journal_recovery(self):
        with tempfile.TemporaryDirectory() as d:
            j = journal.Journal(d, "crash")
            j.append({"tag": "t", "run_id": "crash", "test": "a", "phase": "p",
                      "depth": 0, "metric": "m", "value": 1})
            j.close()
            recovered = journal.recover(d)
            self.assertEqual(recovered, ["crash"])
            self.assertTrue(os.path.isfile(os.path.join(d, "run-crash.json")))
            self.assertFalse(os.path.exists(j.path))

    def test_journal_recovery_nested(self):
        with tempfile.TemporaryDirectory() as d:
            nested = os.path.join(d, "experiment")
            os.makedirs(nested)
            j = journal.Journal(nested, "deep")
            j.append({"tag": "t", "run_id": "deep", "test": "a", "phase": "p",
                      "depth": 0, "metric": "m", "value": 1})
            j.close()
            recovered = journal.recover(d)
            self.assertEqual(recovered, ["deep"])
            self.assertTrue(os.path.isfile(os.path.join(nested, "run-deep.json")))
            self.assertFalse(os.path.exists(j.path))


if __name__ == "__main__":
    unittest.main()
