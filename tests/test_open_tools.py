import copy
import unittest
from open_tools import validate, check_url, normalized

def item():
    return {"id": "test-item", "translations": {
        "cs": {"title": "Český titul", "body": "Ukázkový text."},
        "sk": {"title": "Slovenský titul", "body": "Ukážkový text."},
        "en": {"title": "English title", "body": "Example text."},
        "uk": {"title": "Українська назва", "body": "Приклад тексту."}
    }, "links": ["https://example.org/resource"]}

class ValidatorTests(unittest.TestCase):
    def test_valid(self):
        self.assertTrue(validate([item()])["valid"])
    def test_empty(self):
        self.assertTrue(validate([])["valid"])
    def test_missing_language(self):
        a = item()
        del a["translations"]["uk"]
        self.assertIn("missing_translation", [i["reason"] for i in validate([a])["issues"]])
    def test_duplicates(self):
        a = item()
        b = copy.deepcopy(a)
        b["id"] = "second"
        b["translations"]["cs"]["title"] = " ČESKÝ TITUL! "
        self.assertIn("exact_normalized_duplicate", [i["reason"] for i in validate([a, b])["issues"]])
    def test_duplicate_id(self):
        self.assertIn("duplicate_id", [i["reason"] for i in validate([item(), item()])["issues"]])
    def test_bad_record(self):
        self.assertFalse(validate([None])["valid"])
    def test_bad_root(self):
        self.assertFalse(validate({"items": []})["valid"])
    def test_bad_url(self):
        for url in ["http://example.org", "https://user:pass@example.org", "javascript:alert(1)", "https://", "https://example.org:9"]:
            self.assertFalse(check_url(url))
    def test_good_url(self):
        self.assertTrue(check_url("https://example.org/page"))
    def test_unicode(self):
        self.assertEqual(normalized("Příklad"), normalized("Příklad"))
    def test_blank_body(self):
        a = item()
        a["translations"]["en"]["body"] = "  "
        self.assertFalse(validate([a])["valid"])
    def test_invalid_id(self):
        a = item()
        a["id"] = "../wrong"
        self.assertFalse(validate([a])["valid"])
if __name__ == "__main__":
    unittest.main()
