"""Exercise the stage-one CLI and its errors."""

import io
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

from src.main import main


class CliTests(unittest.TestCase):
    """Check CLI options and failure messages."""

    def test_intermediate_cli(self) -> None:
        """Print IR when the test flag is provided."""
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "program.txt"
            target = Path(directory) / "program.bin"
            source.write_text("stack += 180\n", encoding="utf-8")
            capture = io.StringIO()
            with redirect_stdout(capture):
                result = main([
                    "assemble", "--source", str(source),
                    "--output", str(target), "--test",
                ])
            self.assertEqual(result, 0)
            self.assertIn("A=17, B=180", capture.getvalue())
            self.assertFalse(target.exists())

    def test_missing_source(self) -> None:
        """Provide an error status for nonexistent source files."""
        with tempfile.TemporaryDirectory() as directory:
            missing = Path(directory) / "missing.txt"
            output = Path(directory) / "output.bin"
            error_output = io.StringIO()
            with redirect_stderr(error_output):
                with self.assertRaises(SystemExit) as result:
                    main([
                        "assemble", "--source", str(missing),
                        "--output", str(output),
                    ])
            self.assertEqual(result.exception.code, 1)
            self.assertIn("Error:", error_output.getvalue())


if __name__ == "__main__":
    unittest.main()
