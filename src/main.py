"""Command-line interface for the staged virtual machine project."""

import argparse
from pathlib import Path

from .assembler import AssemblyError, assemble_file, show_intermediate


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
    """Show parsed instructions in the initial prototype."""
    instructions = assemble_file(args.source)
    print(f"Parsed instructions: {len(instructions)}")
    print(f"Requested output: {args.output}")
    if args.test:
        print(show_intermediate(instructions))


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
