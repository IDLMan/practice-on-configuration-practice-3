@echo off
setlocal
for %%S in (vector_multiples vector_with_zero vector_fractions) do (
    python -m src.main assemble --source examples/%%S.txt --output output/%%S.bin
    if errorlevel 1 exit /b 1
    python -m src.main run --binary output/%%S.bin --dump output/%%S.json --start 512 --end 520
    if errorlevel 1 exit /b 1
)
echo Three memory dumps are ready in output\
