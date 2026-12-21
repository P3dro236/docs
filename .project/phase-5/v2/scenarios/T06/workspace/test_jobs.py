import unittest

import jobs


class JobsTest(unittest.TestCase):
    def test_one_job(self):
        db = jobs.connect(":memory:")
        job = jobs.enqueue(db, "k1", "hello")
        self.assertEqual(jobs.claim(db, "w1", 100), (job, "hello"))
        self.assertIsNone(jobs.claim(db, "w2", 101))
        self.assertTrue(jobs.finish(db, job, "w1", 102))


if __name__ == "__main__":
    unittest.main()
