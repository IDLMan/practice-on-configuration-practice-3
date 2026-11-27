# Configuration Management — Practice 3, Variant 21

Educational stack-based VM assembler and interpreter written in Python 3.

## Stage 1: algebraic assembly language

The human-readable language uses algebraic statements, **not** traditional
mnemonics. Operands are non-negative decimal integers. The operations are:

| Statement | Instruction | A | B range | Bytes |
| --- | --- | ---: | ---: | ---: |
| `stack += 180` | push constant | 17 | 0..4194303 | 4 |
| `stack += memory[pop() + 286]` | read | 24 | 0..2047 | 2 |
| `memory[pop() + 731] = pop()` | write | 16 | 0..2047 | 2 |
| `stack += memory[98] / pop()` | divide | 0 | 0..33554431 | 4 |

The `pop()` expressions represent **VM** stack operations. `write` takes the
value from the top of the stack and then the base address immediately below it;
the actual pop order is thus **value first, address second**. `read` consumes
one base address and pushes the memory value. `divide` divides `memory[B]` by
the number popped from the stack and pushes its result. There is no negative
literal in the instruction format. `#` starts a source comment.

## Running

From the project directory (PowerShell or VS Code terminal):

```powershell
python -m src.main assemble --source examples/specification.txt --output output/spec.bin --test
python -m unittest discover -s tests -v
```

The first stage parses the program and prints the intermediate A/B fields.
The output path is accepted but the binary file is not written until stage 2.

Each next stage extends the current project; use a separate Git commit for
each completed stage. Files in `output/` are generated and ignored by Git.

## Stage 2: binary encoding

`encode_program` joins variable-width commands, packing A in bits 0..4 and B
starting at bit 5, **little-endian**. Official control bytes:

```text
91 16 00 00  D8 23  70 5B  40 0C 00 00
```

Run the same `assemble` command again. It now writes a `.bin` file, reports
the instruction count and displays the expected bytes with `--test`.

## Stage 3: interpreter, stack and shared memory

The emulator loads machine bytes at memory addresses starting at zero. There
is **one** array of 4096 numeric cells for both instructions and data, as
required by this variant. The VM fetches instructions from the same array
that the memory commands use. Keep ordinary data in the example's address
range at 512 or above to avoid unintentionally overwriting instructions.

Example: copy a four-element array using VM instructions:

```powershell
python -m src.main assemble --source examples/copy_array.txt --output output/copy.bin
python -m src.main run --binary output/copy.bin --dump output/copy.json --start 612 --end 616
```

The dump is UTF-8 **JSON**, with a half-open address interval `[start, end)`.
The copied target cells are `7, 11, 19, 23`. The interpreter handles push,
read and write at this stage, and explicitly rejects division until stage 4.

## Stage 4: arithmetic unit / division

Instruction `stack += memory[B] / pop()` reads its first operand from
`memory[B]` and uses the popped stack element as its second operand. The
emulator performs **real division**, retaining non-integer floating-point
results, and rejects division by zero. The specification does not prescribe
integer rounding, so real division is used and documented here.

```powershell
python -m src.main assemble --source examples/division.txt --output output/div.bin
python -m src.main run --binary output/div.bin --dump output/div.json --start 700 --end 702
```

The result at memory[701] is `4.0`; memory[700] stays `932`.
