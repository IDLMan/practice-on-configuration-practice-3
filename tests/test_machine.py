"""Verify instruction execution, unified memory and JSON dumps."""

import json
import tempfile
import unittest
from pathlib import Path

from src.assembler import assemble_file, assemble_text
from src.encoding import encode_program
from src.machine import Machine, MachineError

ROOT = Path(__file__).resolve().parents[1]


def machine_for(source: str) -> Machine:
    """Assemble, load and execute a short test program."""
    vm = Machine(encode_program(assemble_text(source)))
    vm.run()
    return vm


class MachineTests(unittest.TestCase):
    """Test the common code/data array and stack operations."""

    def test_push(self) -> None:
        """Load a constant onto the stack."""
        self.assertEqual(machine_for("stack += 180").stack, [180])

    def test_write_and_read(self) -> None:
        """Store and load memory using stack base addresses."""
        program = "\n".join([
            "stack += 512",
            "stack += 777",
            "memory[pop() + 0] = pop()",
            "stack += 510",
            "stack += memory[pop() + 2]",
        ])
        self.assertEqual(machine_for(program).stack, [777])

    def test_copy_array(self) -> None:
        """Copy four values from source memory into destination cells."""
        program = encode_program(assemble_file(
            ROOT / "examples/copy_array.txt"
        ))
        vm = Machine(program)
        vm.run()
        self.assertEqual(vm.memory[512:516], [7, 11, 19, 23])
        self.assertEqual(vm.memory[612:616], [7, 11, 19, 23])

    def test_unified_memory(self) -> None:
        """Read an opcode byte from the same memory used for data."""
        vm = machine_for("stack += 0\nstack += memory[pop() + 0]")
        self.assertEqual(vm.stack, [17])
        self.assertEqual(vm.memory[0], 17)

    def test_stack_underflow(self) -> None:
        """Reject a memory access when the address stack is empty."""
        with self.assertRaisesRegex(MachineError, "underflow"):
            machine_for("stack += memory[pop() + 0]")

    def test_invalid_address(self) -> None:
        """Reject an out-of-range data access."""
        with self.assertRaisesRegex(MachineError, "range"):
            machine_for("stack += 4095\nstack += memory[pop() + 1]")

    def test_unimplemented_division(self) -> None:
        """Keep the fourth operation for the following development stage."""
        with self.assertRaisesRegex(MachineError, "stage 4"):
            machine_for("stack += 2\nstack += memory[500] / pop()")

    def test_dump_json(self) -> None:
        """Save and parse a requested half-open JSON memory interval."""
        vm = machine_for("stack += 512\nstack += 42\nmemory[pop() + 0] = pop()")
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "memory.json"
            vm.save_dump(path, 512, 514)
            data = json.loads(path.read_text(encoding="utf-8"))
        self.assertEqual(data["cells"], [
            {"address": 512, "value": 42},
            {"address": 513, "value": 0},
        ])

    def test_invalid_dump(self) -> None:
        """Validate dump range before extracting values."""
        with self.assertRaises(MachineError):
            Machine(b"").dump(20, 10)


if __name__ == "__main__":
    unittest.main()
