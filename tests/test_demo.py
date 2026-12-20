"""Checks for the defense menu and command shortcuts."""
from contextlib import redirect_stdout, redirect_stderr
from io import StringIO
import unittest
from unittest.mock import patch

from src import demo


class DemoTests(unittest.TestCase):
    """Exercise the actual demonstrations and shortcut routing."""

    def capture(self, args):
        """Collect output from one shortcut invocation."""
        output = StringIO()
        with redirect_stdout(output), redirect_stderr(output):
            status = demo.main(args)
        return status, output.getvalue()

    def test_parser(self):
        status, output = self.capture(["parser"])
        self.assertEqual(status, 0)
        self.assertIn("declaration", output)

    def test_constants(self):
        status, output = self.capture(["constants"])
        self.assertEqual(status, 0)
        self.assertIn("'users': 10", output)

    def test_examples(self):
        status, output = self.capture(["examples"])
        self.assertEqual(status, 0)
        for name in demo.EXAMPLES:
            self.assertIn(f"{name}.cfg", output)
        self.assertIn("port: 8080", output)

    def test_original_cli(self):
        status, output = self.capture(["-i", "examples/network.cfg"])
        self.assertEqual(status, 0)
        self.assertTrue(output.startswith("server:"))

    def test_errors(self):
        status, output = self.capture(["errors"])
        self.assertEqual(status, 0)
        self.assertIn("Unknown constant", output)
        self.assertIn("Ошибка", output)

    def test_custom(self):
        with patch("builtins.input", side_effect=["{a: 42;}", ""]):
            status, output = self.capture(["custom"])
        self.assertEqual(status, 0)
        self.assertIn("a: 42", output)

    def test_menu(self):
        with patch("builtins.input", side_effect=["2", "", "0"]):
            status, output = self.capture([])
        self.assertEqual(status, 0)
        self.assertIn("'users': 10", output)

    def test_docs_on_mac(self):
        """The help points to the macOS text editor, not Notepad."""
        with patch("src.demo.sys.platform", "darwin"):
            status, output = self.capture(["docs"])
        self.assertEqual(status, 0)
        self.assertIn("open -a TextEdit README.md", output)

    def test_test_shortcut(self):
        with patch("src.demo.subprocess.run") as runner:
            runner.return_value.returncode = 1
            status, _ = self.capture(["test"])
        self.assertEqual(status, 1)
        self.assertIn("unittest", runner.call_args.args[0])
