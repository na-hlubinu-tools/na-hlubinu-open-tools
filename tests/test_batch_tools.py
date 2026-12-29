import copy
import unittest
from batch_tools import plan_batches
from test_open_tools import item

def records(n):
    rows = []
    for i in range(n):
        row = copy.deepcopy(item())
        row["id"] = f"synthetic-{i}"
        for loc in row["translations"].values():
            loc["title"] += f" {i}"
            loc["body"] += f" {i}"
        rows.append(row)
    return rows

class BatchTests(unittest.TestCase):
    def test_sizes(self):
        plan = plan_batches(records(45), 20)
        self.assertEqual([x["count"] for x in plan["batches"]], [20, 20, 5])
    def test_cross_batch_duplicate(self):
        rows = records(3)
        rows[2]["translations"]["cs"]["title"] = rows[0]["translations"]["cs"]["title"]
        result = plan_batches(rows, 1)
        self.assertFalse(result["valid"])
        self.assertEqual(result["batches"], [])
    def test_determinism(self):
        self.assertEqual(plan_batches(records(3)), plan_batches(records(3)))
    def test_modified_body_changes_fingerprint(self):
        rows = records(3)
        before = plan_batches(rows)["batches"][0]["sha256"]
        rows[0]["translations"]["en"]["body"] += " changed"
        self.assertNotEqual(before, plan_batches(rows)["batches"][0]["sha256"])
    def test_empty(self):
        self.assertEqual(plan_batches([])["batches"], [])
    def test_invalid_size(self):
        for size in (0, 1001, True, 2.5):
            with self.assertRaises(ValueError):
                plan_batches([], size)
    def test_thousand(self):
        plan = plan_batches(records(1000), 20)
        self.assertTrue(plan["valid"])
        self.assertEqual(len(plan["batches"]), 50)
        self.assertEqual(sum(b["count"] for b in plan["batches"]), 1000)
