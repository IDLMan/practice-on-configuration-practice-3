"""Instruction definitions and intermediate representation for variant 21."""

from dataclasses import dataclass


@dataclass(frozen=True)
class OperationSpec:
    """Describe one machine command and its numeric field limits."""

    opcode: int
    byte_size: int
    operand_bits: int


OPERATIONS = {
    "push": OperationSpec(17, 4, 22),
    "read": OperationSpec(24, 2, 11),
    "write": OperationSpec(16, 2, 11),
    "divide": OperationSpec(0, 4, 25),
}
OPCODE_BITS = 5
OPCODE_MASK = (1 << OPCODE_BITS) - 1
OPERATIONS_BY_CODE = {
    spec.opcode: (name, spec)
    for name, spec in OPERATIONS.items()
}


@dataclass(frozen=True)
class Instruction:
    """Store a decoded operation, operand and original source line."""

    operation: str
    operand: int
    line_number: int = 0

    @property
    def spec(self) -> OperationSpec:
        """Return the bit layout for this operation."""
        return OPERATIONS[self.operation]

    def fields(self) -> dict[str, int]:
        """Expose A and B fields exactly as in the task statement."""
        return {"A": self.spec.opcode, "B": self.operand}
