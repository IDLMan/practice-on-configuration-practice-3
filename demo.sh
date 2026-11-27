#!/bin/sh
set -eu
for name in vector_multiples vector_with_zero vector_fractions; do
    python3 -m src.main assemble \
        --source "examples/$name.txt" --output "output/$name.bin"
    python3 -m src.main run \
        --binary "output/$name.bin" --dump "output/$name.json" \
        --start 512 --end 520
done
