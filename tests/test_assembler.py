"""Test the initial algebraic parser and intermediate representation."""

import unittest
from pathlib import Path

from src.assembler import AssemblyError, assemble_text, show_intermediate


ROOT = Path(__file__).resolve().parents[1]


class ParserTests(unittest.TestCase):
    """Validate the parser against the statement's four commands."""

    def test_examples(self) -> None:
        """Recover specified command codes and field values."""
        source = (ROOT / "examples/specification.txt").read_text(
            encoding="utf-8"
        )
        fields = [item.fields() for item in assemble_text(source)]
        self.assertEqual(fields, [
            {"A": 17, "B": 180},
            {"A": 24, "B": 286},
            {"A": 16, "B": 731},
            {"A": 0, "B": 98},
        ])

    def test_blank_lines_comments(self) -> None:
        """Ignore blank lines, inline comments and whitespace."""
        program = "\n # test\nstack  +=  15  # push\n\n"
        self.assertEqual(len(assemble_text(program)), 1)

    def test_invalid_syntax(self) -> None:
        """Reject traditional assembler mnemonics and unknown syntax."""
        with self.assertRaisesRegex(AssemblyError, "Line 2"):
            assemble_text("stack += 10\npush 9")

    def test_operand_range(self) -> None:
        """Reject values that do not fit their instruction field."""
        with self.assertRaises(AssemblyError):
            assemble_text("stack += memory[pop() + 2048]")

    def test_negative_operand(self) -> None:
        """Disallow negative bit-field values."""
        with self.assertRaises(AssemblyError):
            assemble_text("stack += -7")

    def test_intermediate_display(self) -> None:
        """Provide A/B field names required by the first stage."""
        self.assertIn("A=17, B=3", show_intermediate(
            assemble_text("stack += 3")
        ))


if __name__ == "__main__":
    unittest.main()
