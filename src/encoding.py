"""Encode and decode the variable-width bytecode of variant 21."""

from .instructions import (
    Instruction,
    OPCODE_MASK,
    OPCODE_BITS,
    OPERATIONS_BY_CODE,
)


class BytecodeError(ValueError):
    """Indicate a malformed or unrecognized machine instruction."""


def encode_instruction(instruction: Instruction) -> bytes:
    """Pack unsigned A and B bit fields in little-endian order."""
    bits = instruction.operand << OPCODE_BITS
    number = bits | instruction.spec.opcode
    return number.to_bytes(instruction.spec.byte_size, "little")


def encode_program(instructions: list[Instruction]) -> bytes:
    """Concatenate machine instructions of two or four bytes."""
    return b"".join(encode_instruction(item) for item in instructions)


def decode_instruction(
    data: bytes | bytearray | list[int | float],
    position: int,
    program_size: int,
) -> tuple[Instruction, int]:
    """Read one bytecode instruction and return the next offset."""
    if not 0 <= position < program_size:
        raise BytecodeError("Instruction offset is out of range")
    opcode = int(data[position]) & OPCODE_MASK
    if opcode not in OPERATIONS_BY_CODE:
        raise BytecodeError(f"Unknown opcode {opcode} at byte {position}")
    name, spec = OPERATIONS_BY_CODE[opcode]
    end = position + spec.byte_size
    if end > program_size:
        raise BytecodeError("Truncated instruction at end of program")
    fragment = data[position:end]
    if any(not isinstance(value, int) for value in fragment):
        raise BytecodeError("Bytecode contains noninteger memory cells")
    number = int.from_bytes(bytes(fragment), "little")
    operand = number >> OPCODE_BITS
    if operand >= (1 << spec.operand_bits):
        raise BytecodeError("Nonzero reserved bits in instruction")
    return Instruction(name, operand), end
