"""Tests for syntax, evaluation and command-line behavior."""
import subprocess
import sys
import unittest
from pathlib import Path

from lark.exceptions import UnexpectedInput
import yaml

from src.compiler import ConfigError, compile_config


class ConfigTests(unittest.TestCase):
    """Exercise all language constructs."""

    def test_values(self):
        cases = {
            "0": 0, "0012": 12, "[]": [], "{}": {},
            "[1, [2], {a: 3;}]": [1, [2], {"a": 3}],
            "{A_1: {b: [4];}; C: 2;}": {"A_1": {"b": [4]}, "C": 2},
            "C comment\n=begin\nignored\n=end\n7": 7,
            "5 -> a |a| -> b [|a|, |b|]": [5, 5],
            "{a: 1;} -> x [|x|]": [{"a": 1}],
            "[1, 2] -> x {a: |x|;}": {"a": [1, 2]},
        }
        for source, expected in cases.items():
            with self.subTest(source=source):
                self.assertEqual(compile_config(source), expected)

    def test_syntax_errors(self):
        for source in ("", "-1", "1.2", "[1 2]", "{a: 1}",
                       "{_a: 1;}", "=begin unfinished", "|a", "[1,]"):
            with self.subTest(source=source):
                with self.assertRaises(UnexpectedInput):
                    compile_config(source)

    def test_semantic_errors(self):
        for source in ("|missing|", "1 -> a 2 -> a |a|",
                       "{a: 1; a: 2;}", "|a| -> a |a|"):
            with self.subTest(source=source):
                with self.assertRaises(ConfigError):
                    compile_config(source)

    def test_examples(self):
        for path in sorted(Path("examples").glob("*.cfg")):
            with self.subTest(path=path):
                result = subprocess.run(
                    [sys.executable, "-m", "src.main", "-i", str(path)],
                    capture_output=True, text=True, check=True,
                )
                expected = compile_config(path.read_text(encoding="utf-8"))
                self.assertEqual(yaml.safe_load(result.stdout), expected)

    def test_missing_file(self):
        result = subprocess.run(
            [sys.executable, "-m", "src.main", "-i", "missing.cfg"],
            capture_output=True, text=True,
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(result.stdout, "")
        self.assertIn("Error:", result.stderr)
