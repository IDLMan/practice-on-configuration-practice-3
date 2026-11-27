"""Check CLI execution against a compiled short program."""

import json
import tempfile
import unittest
from pathlib import Path

from src.main import main


class RunnerTests(unittest.TestCase):
    """Validate file parameters and dump generation end-to-end."""

    def test_compilation_and_dump(self) -> None:
        """Compile an assignment and inspect its execution dump."""
        with tempfile.TemporaryDirectory() as directory:
            folder = Path(directory)
            source = folder / "input.txt"
            binary = folder / "program.bin"
            dump = folder / "result.json"
            source.write_text("\n".join([
                "stack += 900", "stack += 42",
                "memory[pop() + 0] = pop()",
            ]), encoding="utf-8")
            self.assertEqual(main([
                "assemble", "--source", str(source),
                "--output", str(binary),
            ]), 0)
            self.assertEqual(main([
                "run", "--binary", str(binary),
                "--dump", str(dump), "--start", "900", "--end", "901",
            ]), 0)
            data = json.loads(dump.read_text(encoding="utf-8"))
            self.assertEqual(data["cells"][0]["value"], 42)


if __name__ == "__main__":
    unittest.main()
