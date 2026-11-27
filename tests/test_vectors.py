"""Check eight-element in-place division for three different vectors."""

import json
import tempfile
import unittest
from pathlib import Path

from src.assembler import assemble_file
from src.encoding import encode_program
from src.machine import Machine

ROOT = Path(__file__).resolve().parents[1]
CASE_NAMES = (
    "vector_multiples",
    "vector_with_zero",
    "vector_fractions",
)
VECTOR_START = 512
VECTOR_LENGTH = 8
DIVISOR = 233


class VectorTests(unittest.TestCase):
    """Verify three complete source/compile/run/dump scenarios."""

    def test_three_vectors(self) -> None:
        """Divide each original vector element by 233 in-place."""
        for name in CASE_NAMES:
            with self.subTest(case=name):
                self.verify_case(name)

    def verify_case(self, name: str) -> None:
        """Compare a computed vector with its independently defined data."""
        source = ROOT / "examples" / f"{name}.txt"
        expected_file = ROOT / "examples" / f"{name}_expected.json"
        reference = json.loads(expected_file.read_text(encoding="utf-8"))
        vm = Machine(encode_program(assemble_file(source)))
        vm.run()
        for index, value in enumerate(reference["inputs"]):
            target = VECTOR_START + index
            self.assertAlmostEqual(vm.memory[target], value / DIVISOR)
        self.assertEqual(len(reference["expected"]), VECTOR_LENGTH)
        self.assertEqual(vm.stack, [])

    def test_dump_has_eight_cells(self) -> None:
        """Persist exactly eight result values in an output JSON dump."""
        source = ROOT / "examples/vector_multiples.txt"
        vm = Machine(encode_program(assemble_file(source)))
        vm.run()
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "dump.json"
            vm.save_dump(target, VECTOR_START, VECTOR_START + VECTOR_LENGTH)
            result = json.loads(target.read_text(encoding="utf-8"))
        self.assertEqual(len(result["cells"]), VECTOR_LENGTH)
        self.assertEqual(result["cells"][0]["value"], 2.0)
        self.assertEqual(result["cells"][-1]["value"], 9.0)

    def test_instruction_count(self) -> None:
        """Use a constant sequence of loads, division and in-place stores."""
        source = ROOT / "examples/vector_multiples.txt"
        vm = Machine(encode_program(assemble_file(source)))
        vm.run()
        self.assertEqual(vm.instruction_count, 56)


if __name__ == "__main__":
    unittest.main()
