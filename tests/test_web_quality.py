import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from check_html import check_tree


class WebQualityTests(unittest.TestCase):
    def test_good_example(self):
        result = check_tree(ROOT / "fixtures" / "good")
        self.assertEqual(result["pages_checked"], 1)
        self.assertEqual(result["issues"], [])

    def test_bad_example(self):
        result = check_tree(ROOT / "fixtures" / "bad")
        codes = [i["code"] for i in result["issues"]]
        self.assertIn("MISSING_LANG", codes)
        self.assertIn("MISSING_TITLE", codes)
        self.assertIn("MISSING_ALT", codes)
        self.assertIn("MISSING_LABEL", codes)
        self.assertEqual(codes.count("BROKEN_LOCAL_LINK"), 2)

    def test_labels_and_decorative_images(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "pixel.svg").write_text("<svg/>", encoding="utf-8")
            (root / "index.html").write_text(
                '<html lang="en"><title>Sample</title><img src="pixel.svg" alt="">'
                '<label for="x">Input</label><input id="x">'
                '<label>Wrapped <input></label><input aria-label="Other">'
                '<span id="n">Named</span><input aria-labelledby="n">'
                '<input type="hidden"><a href="https://example.invalid">Remote</a></html>',
                encoding="utf-8",
            )
            self.assertEqual(check_tree(root)["issues"], [])

    def test_missing_aria_label_target(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "index.html").write_text('<html lang="en"><title>Test</title><input aria-labelledby="absent"></html>', encoding="utf-8")
            self.assertIn("MISSING_LABEL", [i["code"] for i in check_tree(root)["issues"]])


if __name__ == "__main__":
    unittest.main()
