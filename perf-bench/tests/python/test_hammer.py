"""Load generator job: metrics rows, streamed text and cancellation."""
import os
import sys
import tempfile
import time
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from perfbench import jobs  # noqa: E402
from tests.python.fake_server import FakeServer  # noqa: E402


class HammerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.fake = FakeServer().__enter__()
        cls.tmp = tempfile.TemporaryDirectory()
        cls.mgr = jobs.JobManager(cls.tmp.name)

    @classmethod
    def tearDownClass(cls):
        cls.fake.__exit__(None, None, None)
        cls.tmp.cleanup()

    def _wait(self, job, timeout=20):
        end = time.time() + timeout
        while time.time() < end and job.status not in ("completed", "cancelled", "failed"):
            time.sleep(0.05)
        job.thread.join(timeout=5)
        return job

    def test_streaming_metrics_and_text(self):
        job = self.mgr.start_hammer({
            "host": "127.0.0.1", "port": self.fake.port, "model": "fake-model",
            "prompt": "hello world", "max_tokens": 4, "duration": 0.4,
            "concurrency": 1, "timeout": 10, "temperature": 0.7})
        self._wait(job)
        self.assertEqual(job.status, "completed", job.error)
        self.assertEqual(job.result["errors"], 0)
        self.assertGreaterEqual(job.result["ok"], 1)
        self.assertGreaterEqual(len(job.rows), 1)
        row = job.rows[0]
        self.assertTrue(row["ok"])
        self.assertGreater(row["gen_tps"], 0)
        self.assertGreaterEqual(row["ttft_s"], 0)
        self.assertGreater(row["completion_tokens"], 0)
        kinds = [e["type"] for e in job.events]
        self.assertIn("text", kinds)
        self.assertIn("row", kinds)
        text = next(e for e in job.events if e["type"] == "text")["text"]
        self.assertIn("tok0", text)

    def test_second_hammer_is_rejected(self):
        job = self.mgr.start_hammer({
            "host": "127.0.0.1", "port": self.fake.port, "model": "fake-model",
            "duration": 30, "concurrency": 1, "timeout": 10})
        try:
            with self.assertRaises(jobs.locking.BenchmarkBusy):
                self.mgr.start_hammer({
                    "host": "127.0.0.1", "port": self.fake.port,
                    "model": "fake-model", "duration": 1, "concurrency": 1})
        finally:
            self.mgr.cancel(job.job_id)
            job.thread.join(timeout=10)

    def test_cancel_stops_the_job(self):
        job = self.mgr.start_hammer({
            "host": "127.0.0.1", "port": self.fake.port, "model": "fake-model",
            "duration": 60, "concurrency": 1, "timeout": 10})
        self.mgr.cancel(job.job_id)
        job.thread.join(timeout=15)
        self.assertEqual(job.status, "cancelled")


if __name__ == "__main__":
    unittest.main()
