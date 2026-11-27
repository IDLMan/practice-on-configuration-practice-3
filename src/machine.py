"""Stack virtual machine with shared code and data memory."""

import json
from pathlib import Path

from .encoding import BytecodeError, decode_instruction
from .instructions import Instruction

MEMORY_CELLS = 4096
Value = int | float


class MachineError(ValueError):
    """Indicate a stack, address or execution error in the VM."""


class Machine:
    """Execute instructions within a single code-and-data memory array."""

    def __init__(self, program: bytes) -> None:
        """Load bytecode at address zero into the unified memory."""
        if len(program) > MEMORY_CELLS:
            raise MachineError("Program exceeds machine memory")
        self.memory: list[Value] = [0] * MEMORY_CELLS
        self.memory[:len(program)] = list(program)
        self.stack: list[Value] = []
        self.program_size = len(program)
        self.instruction_pointer = 0
        self.instruction_count = 0

    def pop(self) -> Value:
        """Remove a value from the stack or report underflow."""
        if not self.stack:
            raise MachineError("Stack underflow")
        return self.stack.pop()

    def address(self, value: Value, offset: int = 0) -> int:
        """Validate an integer memory address before accessing it."""
        if not isinstance(value, int):
            raise MachineError("Address must be an integer")
        result = value + offset
        if not 0 <= result < MEMORY_CELLS:
            raise MachineError(f"Address out of range: {result}")
        return result

    def execute(self, instruction: Instruction) -> None:
        """Dispatch a single basic instruction to its stack operation."""
        operand = instruction.operand
        if instruction.operation == "push":
            self.stack.append(operand)
        elif instruction.operation == "read":
            location = self.address(self.pop(), operand)
            self.stack.append(self.memory[location])
        elif instruction.operation == "write":
            value = self.pop()
            location = self.address(self.pop(), operand)
            self.memory[location] = value
        elif instruction.operation == "divide":
            denominator = self.pop()
            if denominator == 0:
                raise MachineError("Division by zero")
            numerator = self.memory[self.address(operand)]
            self.stack.append(numerator / denominator)
        else:
            raise MachineError(
                f"Unsupported operation: {instruction.operation}"
            )

    def run(self) -> None:
        """Fetch, decode and execute program bytes from shared memory."""
        while self.instruction_pointer < self.program_size:
            try:
                instruction, position = decode_instruction(
                    self.memory,
                    self.instruction_pointer,
                    self.program_size,
                )
            except BytecodeError as error:
                raise MachineError(str(error)) from error
            self.instruction_pointer = position
            self.execute(instruction)
            self.instruction_count += 1

    def dump(self, start: int, end: int) -> dict:
        """Extract a half-open interval of memory addresses."""
        if not 0 <= start < end <= MEMORY_CELLS:
            raise MachineError("Invalid dump range; expected start < end")
        return {
            "range": {"start": start, "end": end},
            "cells": [
                {"address": address, "value": self.memory[address]}
                for address in range(start, end)
            ],
        }

    def save_dump(self, target: Path, start: int, end: int) -> None:
        """Save memory dump as a pretty-printed UTF-8 JSON file."""
        target.parent.mkdir(parents=True, exist_ok=True)
        content = json.dumps(self.dump(start, end), indent=2)
        target.write_text(content + "\n", encoding="utf-8")
