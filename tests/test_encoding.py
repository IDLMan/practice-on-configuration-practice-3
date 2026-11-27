"""Confirm exact machine code and decoding of the reference examples."""

import unittest
from pathlib import Path

from src.assembler import assemble_file
from src.encoding import (
    BytecodeError,
    decode_instruction,
    encode_instruction,
    encode_program,
)

ROOT = Path(__file__).resolve().parents[1]
REFERENCE_BYTES = bytes([
    0x91, 0x16, 0x00, 0x00,
    0xD8, 0x23,
    0x70, 0x5B,
    0x40, 0x0C, 0x00, 0x00,
])


class EncodingTests(unittest.TestCase):
    """Check official byte examples and invalid instructions."""

    def test_exact_reference_bytes(self) -> None:
        """Match every reference byte from pages 88-89, in order."""
        instructions = assemble_file(ROOT / "examples/specification.txt")
        self.assertEqual(encode_program(instructions), REFERENCE_BYTES)

    def test_instruction_widths(self) -> None:
        """Confirm four/two/two/four byte instruction sizes."""
        instructions = assemble_file(ROOT / "examples/specification.txt")
        lengths = [len(encode_instruction(item)) for item in instructions]
        self.assertEqual(lengths, [4, 2, 2, 4])

    def test_decoding_roundtrip(self) -> None:
        """Recover original instruction names and values from machine code."""
        original = assemble_file(ROOT / "examples/specification.txt")
        offset = 0
        actual = []
        while offset < len(REFERENCE_BYTES):
            item, offset = decode_instruction(
                REFERENCE_BYTES, offset, len(REFERENCE_BYTES)
            )
            actual.append((item.operation, item.operand))
        expected = [(item.operation, item.operand) for item in original]
        self.assertEqual(actual, expected)

    def test_unknown_opcode(self) -> None:
        """Reject opcode values absent from the variant specification."""
        with self.assertRaises(BytecodeError):
            decode_instruction(b"\xff", 0, 1)

    def test_truncated_instruction(self) -> None:
        """Do not decode incomplete multi-byte commands."""
        with self.assertRaisesRegex(BytecodeError, "Truncated"):
            decode_instruction(b"\x91", 0, 1)

    def test_reserved_bits(self) -> None:
        """Report forbidden upper bits in a push-constant instruction."""
        with self.assertRaisesRegex(BytecodeError, "reserved"):
            decode_instruction(b"\x11\x00\x00\x80", 0, 4)


if __name__ == "__main__":
    unittest.main()
