import sys
import unittest
from pathlib import Path
from unittest.mock import patch

lib = Path(__file__).resolve().parents[1] / "lib"
with patch.object(sys, "path", [str(lib), *sys.path]):
    from src.pyCli import config


class ConfigValueTests(unittest.TestCase):
    def setUp(self):
        self.addCleanup(config.remove_section, "app")
        config.read_string("""
            [app]
            options = {"enabled": true, "items": [1, null]}
            count = 42
            label = "42"
            ratio = +.5
            name = example project
            incomplete = [1,
            pattern = %(message)s
            progress = {"label": "50%"}
        """)

    def test_json_values_keep_their_types(self):
        app = config["app"]
        self.assertEqual(app.getvalue("options"), {"enabled": True, "items": [1, None]})
        self.assertIs(type(app.getvalue("count")), int)
        self.assertEqual(app.getvalue("label"), "42")

    def test_non_json_values_use_numeric_or_text_fallbacks(self):
        self.assertEqual(config.getvalue("app", "ratio"), 0.5)
        self.assertEqual(config.getvalue("app", "name"), "example project")
        self.assertEqual(config.getvalue("app", "incomplete"), "[1,")

    def test_standard_config_reads_still_return_strings(self):
        self.assertEqual(config["app"]["count"], "42")
        self.assertEqual(config.get("app", "pattern", raw=True), "%(message)s")

    def test_raw_read_decodes_json_with_literal_percent_signs(self):
        self.assertEqual(config.getvalue("app", "progress", raw=True), {"label": "50%"})
