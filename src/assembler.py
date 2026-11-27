"""Parse an algebraic assembly language into machine instructions."""

import re
from pathlib import Path

from .instructions import Instruction, OPERATIONS


NUMBER = r"(0|[1-9][0-9]*)"
SYNTAX = (
    ("read", rf"stack\s*\+=\s*memory\[pop\(\)\s*\+\s*{NUMBER}\]"),
    ("write", rf"memory\[pop\(\)\s*\+\s*{NUMBER}\]\s*=\s*pop\(\)"),
    ("divide", rf"stack\s*\+=\s*memory\[{NUMBER}\]\s*/\s*pop\(\)"),
    ("push", rf"stack\s*\+=\s*{NUMBER}"),
)
PATTERNS = tuple((name, re.compile(pattern)) for name, pattern in SYNTAX)


class AssemblyError(ValueError):
    """Report an invalid assembly statement or operand."""


def parse_line(line: str, line_number: int) -> Instruction | None:
    """Translate one algebraic statement into a validated instruction."""
    statement = line.split("#", maxsplit=1)[0].strip()
    if not statement:
        return None
    for name, pattern in PATTERNS:
        match = pattern.fullmatch(statement)
        if match is None:
            continue
        operand = int(match.group(1))
        limit = 1 << OPERATIONS[name].operand_bits
        if operand >= limit:
            raise AssemblyError(
                f"Line {line_number}: operand outside range 0..{limit - 1}"
            )
        return Instruction(name, operand, line_number)
    raise AssemblyError(f"Line {line_number}: invalid statement: {statement}")


def assemble_text(text: str) -> list[Instruction]:
    """Build intermediate representation from an assembly source string."""
    instructions = []
    for number, line in enumerate(text.splitlines(), start=1):
        instruction = parse_line(line, number)
        if instruction is not None:
            instructions.append(instruction)
    return instructions


def assemble_file(source: Path) -> list[Instruction]:
    """Read and validate a UTF-8 assembly program."""
    return assemble_text(source.read_text(encoding="utf-8"))


def show_intermediate(instructions: list[Instruction]) -> str:
    """Display instruction fields A and B for stage-one verification."""
    return "\n".join(
        f"{item.operation}: A={item.spec.opcode}, B={item.operand}"
        for item in instructions
    )
