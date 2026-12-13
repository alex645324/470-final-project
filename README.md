# Tiny

Tiny is the CMPSC 470 final project for the Tiny Compilers team (Harsh Patel and Alieel Pozo). It compiles a small, statically typed language to bytecode and runs that bytecode on a stack machine. It requires Python 3.9 or newer. The PLY 3.11 lexer is included under `ply/` with its license notice, so setup requires no downloads.

## Run the compiler and tests

```sh
python3 tiny.py tests/01_proposal.tiny
python3 tiny.py tests/01_proposal.tiny --tokens --ast --bytecode
python3 run_tests.py
```

The proposal program adds 1 through 5 and prints `15` and then `1`, each on its own line. Without flags, a successful run prints just the Tiny program's output. The three inspection flags can also be used individually.

Save bytecode and run it in a separate process with these commands:

```sh
python3 tiny.py tests/01_proposal.tiny --emit sum.tbc
python3 vm.py sum.tbc
```

The compiler reports the stage and line number for a source error, writes the message to standard error, and exits with status 1. Try `python3 tiny.py tests/10_type.tiny` to see a semantic error.

## Language

```text
int n;
bool big;
n = 2 + 3 * 4;
big = n >= 10 and not false;
if (big) {
    print n;
} else {
    print 0;
}
```

- Statements include declarations, assignments, `print`, `if` with an optional `else`, `while`, and standalone blocks. Declarations, assignments, and prints end in semicolons. Control-flow bodies use braces.
- Each block introduces a scope. A declaration is visible from its statement onward. An inner declaration may shadow an outer one. Each time a declaration executes, the variable starts at `0` for `int` or `false` for `bool`.
- Arithmetic `+`, `-`, and `*` and ordering comparisons `<`, `<=`, `>`, and `>=` take two integers. Equality `==` and `!=` requires two operands of the same type. Assignment requires matching types. Conditions and `and`, `or`, and `not` require booleans.
- Precedence from tightest to loosest is parentheses, multiplication, addition and subtraction, one comparison, `not`, `and`, then `or`. Binary expressions at the same level associate left to right. Logical operators evaluate both operands. A negative value can be produced with subtraction, such as `0 - 5`.
- `//` starts a line comment. `print` writes integers in decimal and booleans as `true` or `false`.

## Files

| File | Purpose |
| --- | --- |
| `tiny.py` | Compiler command and inspection flags |
| `scanner.py` | PLY tokens and lexical diagnostics |
| `syntax.py` | Recursive-descent parser and printable AST |
| `semantics.py` | Type checks, symbol tables, and variable slots |
| `codegen.py` | Numbered stack instructions and jump targets |
| `vm.py` | Stack machine and standalone bytecode runner |
| `tests/`, `run_tests.py` | 16 source programs, saved expected results, and the test runner |
| [Report](docs/Tiny_Report.pdf) | Seven-page design and implementation report |
| [Slides](docs/Tiny_Presentation.pptx) | Final project presentation |

The tests check output, diagnostics, and exit status. Each successful fixture also compiles to a temporary bytecode file and runs through the standalone VM.
