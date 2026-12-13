"""Compile and run a Tiny source program."""

import argparse
import json
import sys
from pathlib import Path

from codegen import Generator, format_bytecode
from diagnostics import TinyError
from scanner import scan
from semantics import Analyzer
from syntax import Parser, format_ast
from vm import execute


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("source", type=Path)
    cli.add_argument("--tokens", action="store_true", help="show the scanner tokens")
    cli.add_argument("--ast", action="store_true", help="show the syntax tree")
    cli.add_argument("--bytecode", action="store_true", help="show numbered instructions")
    cli.add_argument("--emit", type=Path, metavar="FILE", help="save bytecode instead of running it")
    args = cli.parse_args()

    try:
        if args.emit is not None and args.emit.resolve() == args.source.resolve():
            raise ValueError("the bytecode file must differ from the source file")
        tokens = scan(args.source.read_text(encoding="utf-8"))
        if args.tokens:
            print("TOKENS")
            for token in tokens:
                print(token)
        program = Parser(tokens).parse()
        if args.ast:
            print("AST")
            print(format_ast(program))
        slot_count = Analyzer().check(program)
        bytecode = Generator().generate(program, slot_count)
        if args.bytecode:
            print("BYTECODE")
            print(format_bytecode(bytecode))
        if args.emit is not None:
            args.emit.write_text(json.dumps(bytecode, indent=2) + "\n", encoding="utf-8")
        else:
            if args.tokens or args.ast or args.bytecode:
                print("OUTPUT")
            execute(bytecode)
    except TinyError as error:
        print(error, file=sys.stderr)
        return 1
    except (OSError, ValueError, RecursionError) as error:
        print(f"Tiny error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
