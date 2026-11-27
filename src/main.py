"""Command-line interface for the staged virtual machine project."""

import argparse
from pathlib import Path

from .assembler import AssemblyError, assemble_file
from .encoding import encode_program
from .machine import Machine, MachineError


def build_parser() -> argparse.ArgumentParser:
    """Construct the assembler command-line parser."""
    parser = argparse.ArgumentParser(description="Variant 21 stack VM")
    commands = parser.add_subparsers(dest="command", required=True)
    assembler = commands.add_parser(
        "assemble", help="assemble a source program"
    )
    assembler.add_argument("--source", type=Path, required=True)
    assembler.add_argument("--output", type=Path, required=True)
    assembler.add_argument("--test", action="store_true")
    runner = commands.add_parser("run", help="execute assembled bytecode")
    runner.add_argument("--binary", type=Path, required=True)
    runner.add_argument("--dump", type=Path, required=True)
    runner.add_argument("--start", type=int, required=True)
    runner.add_argument("--end", type=int, required=True)
    return parser


def run_assemble(args: argparse.Namespace) -> None:
    """Write bytecode and optionally print every encoded instruction."""
    instructions = assemble_file(args.source)
    code = encode_program(instructions)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_bytes(code)
    print(f"Assembled instructions: {len(instructions)}")
    print(f"Binary size: {len(code)} bytes")
    print(f"Saved: {args.output}")
    if args.test:
        for item in instructions:
            encoded = encode_program([item])
            values = ", ".join(f"0x{byte:02X}" for byte in encoded)
            print(f"{item.operation}: {values}")


def run_machine(args: argparse.Namespace) -> None:
    """Execute a bytecode file and save a requested JSON memory interval."""
    machine = Machine(args.binary.read_bytes())
    machine.run()
    machine.save_dump(args.dump, args.start, args.end)
    print(f"Executed instructions: {machine.instruction_count}")
    print(f"JSON memory dump: {args.dump}")


def main(argv: list[str] | None = None) -> int:
    """Handle errors without exposing Python tracebacks to CLI users."""
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        if args.command == "assemble":
            run_assemble(args)
        else:
            run_machine(args)
    except (AssemblyError, MachineError, OSError, UnicodeError) as error:
        parser.exit(1, f"Error: {error}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
