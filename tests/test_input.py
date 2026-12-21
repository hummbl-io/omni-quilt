import io
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch

from omni_quilt.cli import main


class TestInput(unittest.TestCase):
    def test_literal_skips_path_probe(self):
        with (
            patch.object(Path, "is_file", side_effect=AssertionError),
            redirect_stdout(io.StringIO()),
        ):
            self.assertEqual(main(["audit", "--literal", "--", "-notes.txt"]), 0)

    def test_explicit_and_legacy_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "sample.txt"
            path.write_text("Sample headline", encoding="utf-8")
            for flags in ([], ["--file"]):
                stdout = io.StringIO()
                with redirect_stdout(stdout):
                    self.assertEqual(main(["audit", *flags, str(path)]), 0)
                self.assertIn("Sample headline", stdout.getvalue())

    def test_missing_and_invalid_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "PRIVATE"
            for data in (None, b"\xff"):
                if data:
                    path.write_bytes(data)
                err = io.StringIO()
                with redirect_stderr(err), self.assertRaises(SystemExit) as exc:
                    main(["audit", "--file", str(path)])
                self.assertEqual(exc.exception.code, 2)
                self.assertNotIn("PRIVATE", err.getvalue())
