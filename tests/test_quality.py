"""Check project style against the teacher's repository review criteria."""

import ast
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MAX_FILE_LINES = 1000
MAX_LINE_LENGTH = 80
MAX_FUNCTION_LINES = 40
MAX_ARGUMENTS = 7
MAX_COMPLEXITY = 10
ALLOWED_COMPARISON_NUMBERS = {0, 1}
SNAKE_CASE = re.compile(r"^[a-z_][a-z0-9_]*$")


def python_files() -> tuple[Path, ...]:
    """List all Python source and test modules under this project."""
    return tuple(sorted((ROOT / "src").rglob("*.py"))) + tuple(
        sorted((ROOT / "tests").rglob("*.py"))
    )


def complexity(node: ast.FunctionDef) -> int:
    """Compute an AST-based cyclomatic complexity estimate."""
    result = 1
    for part in ast.walk(node):
        if isinstance(part, (ast.If, ast.For, ast.While,
                             ast.ExceptHandler, ast.IfExp)):
            result += 1
        if isinstance(part, ast.BoolOp):
            result += len(part.values) - 1
        if isinstance(part, ast.comprehension):
            result += 1 + len(part.ifs)
    return result


class QualityTests(unittest.TestCase):
    """Protect naming, function size, complexity and repository layout."""

    def test_structure(self) -> None:
        """Demand the five mandatory repository components."""
        for name in ("README.md", ".gitignore", "src", "tests", "run.bat"):
            with self.subTest(path=name):
                self.assertTrue((ROOT / name).exists())

    def test_line_lengths(self) -> None:
        """Require at most 80 columns and 1000 lines per Python file."""
        for path in python_files():
            lines = path.read_text(encoding="utf-8").splitlines()
            with self.subTest(path=path):
                self.assertLessEqual(len(lines), MAX_FILE_LINES)
                self.assertTrue(all(
                    len(line) <= MAX_LINE_LENGTH for line in lines
                ))

    def test_function_rules(self) -> None:
        """Require snake_case, docstrings, bounded size and arguments."""
        for path in python_files():
            tree = ast.parse(path.read_text(encoding="utf-8"))
            for node in ast.walk(tree):
                if isinstance(node, ast.FunctionDef):
                    with self.subTest(file=path.name, name=node.name):
                        self.assertRegex(node.name, SNAKE_CASE)
                        self.assertIsNotNone(ast.get_docstring(node))
                        self.assertLessEqual(
                            node.end_lineno - node.lineno + 1,
                            MAX_FUNCTION_LINES,
                        )
                        self.assertLessEqual(
                            len(node.args.args), MAX_ARGUMENTS
                        )
                        self.assertLessEqual(complexity(node), MAX_COMPLEXITY)

    def test_magic_numbers(self) -> None:
        """Reject non-standard numerical constants in comparisons."""
        for path in python_files():
            tree = ast.parse(path.read_text(encoding="utf-8"))
            for node in ast.walk(tree):
                if not isinstance(node, ast.Compare):
                    continue
                for item in (node.left, *node.comparators):
                    if isinstance(item, ast.Constant):
                        if type(item.value) in (int, float):
                            self.assertIn(
                                item.value, ALLOWED_COMPARISON_NUMBERS
                            )

    def test_alias_names(self) -> None:
        """Require explicit import aliases to use snake_case."""
        for path in python_files():
            tree = ast.parse(path.read_text(encoding="utf-8"))
            for node in ast.walk(tree):
                if isinstance(node, (ast.Import, ast.ImportFrom)):
                    for entry in node.names:
                        if entry.asname is not None:
                            self.assertRegex(entry.asname, SNAKE_CASE)


if __name__ == "__main__":
    unittest.main()
