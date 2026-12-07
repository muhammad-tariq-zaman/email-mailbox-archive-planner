import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import unittest
from main import load_mailboxes, projected_size, verdict


def box(total, older_items, older_mb):
    return {"mailbox": "a@x", "total": total, "items": 100,
            "older_items": older_items, "older_mb": older_mb}


class TestEmailMailboxArchivePlanner(unittest.TestCase):
    def test_archive_now_at_1024_mb(self):
        self.assertEqual(verdict(box(5000, 10, 1024))[0], "ARCHIVE NOW")

    def test_archive_now_at_5000_items(self):
        self.assertEqual(verdict(box(5000, 5000, 10))[0], "ARCHIVE NOW")

    def test_below_both_thresholds_is_plan(self):
        self.assertEqual(verdict(box(5000, 4999, 1023))[0], "PLAN")

    def test_nothing_older_is_none(self):
        label, detail = verdict(box(5000, 0, 0))
        self.assertEqual(label, "NONE")
        self.assertIn("nothing older", detail)

    def test_projected_size_subtracts_older(self):
        self.assertEqual(projected_size(box(51200, 6400, 2048)), 49152)

    def test_projected_size_never_negative_for_valid_rows(self):
        self.assertEqual(projected_size(box(100, 5, 100)), 0)

    def test_load_mailboxes_reads_sample(self):
        boxes, skipped = load_mailboxes(
            os.path.join(os.path.dirname(__file__), "sample-mailboxes.csv"))
        self.assertEqual(len(boxes), 6)
        self.assertEqual(skipped, 0)
        biggest = max(boxes, key=lambda b: b["older_mb"])
        self.assertEqual(biggest["mailbox"], "support@company.local")

    def test_invalid_row_skipped(self):
        import tempfile
        with tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False) as f:
            f.write("mailbox,total_mb,items,older_items,older_size_mb\n"
                    "a@x,soon,100,10,10\nb@x,1000,100,10,10\n")
            path = f.name
        boxes, skipped = load_mailboxes(path)
        self.assertEqual(len(boxes), 1)
        self.assertEqual(skipped, 1)
        os.unlink(path)


if __name__ == "__main__":
    unittest.main()
