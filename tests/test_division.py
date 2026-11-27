"""Check division semantics and zero-divisor handling."""

import unittest
from pathlib import Path

from src.assembler import assemble_file
from src.encoding import encode_program
from src.instructions import Instruction
from src.machine import Machine, MachineError

ROOT = Path(__file__).resolve().parents[1]


class DivisionTests(unittest.TestCase):
    """Validate the required binary ALU operation."""

    def test_divide_and_store(self) -> None:
        """Store memory[700] / 233 in the requested destination cell."""
        source = ROOT / "examples/division.txt"
        machine = Machine(encode_program(assemble_file(source)))
        machine.run()
        self.assertEqual(machine.memory[700], 932)
        self.assertEqual(machine.memory[701], 4.0)
        self.assertEqual(machine.stack, [])

    def test_fraction(self) -> None:
        """Preserve a nonintegral quotient instead of truncating it."""
        machine = Machine(b"")
        machine.memory[600] = 100
        machine.stack.append(233)
        machine.execute(Instruction("divide", 600))
        self.assertAlmostEqual(machine.stack[-1], 100 / 233)

    def test_operand_direction(self) -> None:
        """Divide first operand memory[B] by second operand stack.pop()."""
        machine = Machine(b"")
        machine.memory[600] = 20
        machine.stack.append(4)
        machine.execute(Instruction("divide", 600))
        self.assertEqual(machine.stack[-1], 5.0)

    def test_zero_divisor(self) -> None:
        """Report division by zero as a readable runtime error."""
        machine = Machine(b"")
        machine.memory[600] = 12
        machine.stack.append(0)
        with self.assertRaisesRegex(MachineError, "zero"):
            machine.execute(Instruction("divide", 600))

    def test_negative_quotient(self) -> None:
        """Handle negative numbers already present in data memory."""
        machine = Machine(b"")
        machine.memory[600] = -9
        machine.stack.append(2)
        machine.execute(Instruction("divide", 600))
        self.assertEqual(machine.stack[-1], -4.5)


if __name__ == "__main__":
    unittest.main()
