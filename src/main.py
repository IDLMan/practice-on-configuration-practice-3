"""Command-line interface for the staged virtual machine project."""

import argparse
from pathlib import Path

from .assembler import AssemblyError, assemble_file
from .encoding import encode_program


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


def main(argv: list[str] | None = None) -> int:
    """Handle errors without exposing Python tracebacks to CLI users."""
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        run_assemble(args)
    except (AssemblyError, OSError, UnicodeError) as error:
        parser.exit(1, f"Error: {error}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
