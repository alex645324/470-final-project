"""Execute Tiny stack bytecode. Run directly to load a saved JSON bytecode file."""

import argparse
import json
import operator
import sys
from pathlib import Path


BINARY = {
    "ADD": operator.add,
    "SUB": operator.sub,
    "MUL": operator.mul,
    "LT": operator.lt,
    "GT": operator.gt,
    "LE": operator.le,
    "GE": operator.ge,
    "EQ": operator.eq,
    "NE": operator.ne,
    "AND": operator.and_,
    "OR": operator.or_,
}
NO_OPERAND = BINARY.keys() | {"HALT", "NOT"}
ONE_OPERAND = {"PUSH", "LOAD", "STORE", "JMP", "JZ", "PRINT"}


def validate(bytecode):
    if not isinstance(bytecode, dict):
        raise ValueError("expected a bytecode object")
    slots = bytecode.get("slots")
    code = bytecode.get("code")
    if not isinstance(code, list) or not code:
        raise ValueError("expected a nonempty instruction list")
    if type(slots) is not int or not 0 <= slots <= len(code):
        raise ValueError("invalid slot count")
    for index, instruction in enumerate(code):
        if not isinstance(instruction, (list, tuple)) or not instruction:
            raise ValueError(f"invalid instruction at {index}")
        opcode, *operands = instruction
        if not isinstance(opcode, str):
            raise ValueError(f"invalid opcode at {index}")
        if opcode in NO_OPERAND and not operands:
            continue
        if opcode not in ONE_OPERAND or len(operands) != 1:
            raise ValueError(f"invalid instruction at {index}")
        operand = operands[0]
        if opcode == "PRINT":
            valid = operand in ("int", "bool")
        elif type(operand) is not int:
            valid = False
        elif opcode in ("LOAD", "STORE"):
            valid = 0 <= operand < slots
        elif opcode in ("JMP", "JZ"):
            valid = 0 <= operand < len(code)
        else:
            valid = True
        if not valid:
            raise ValueError(f"invalid operand for {opcode} at {index}")


def execute(bytecode, write=print):
    validate(bytecode)
    code = bytecode["code"]
    memory = [0] * bytecode["slots"]
    stack = []
    pc = 0

    def pop():
        if not stack:
            raise ValueError(f"stack underflow at instruction {pc - 1}")
        return stack.pop()

    while pc < len(code):
        opcode, *operands = code[pc]
        pc += 1
        if opcode == "HALT":
            return
        if opcode == "PUSH":
            stack.append(operands[0])
        elif opcode == "LOAD":
            stack.append(memory[operands[0]])
        elif opcode == "STORE":
            memory[operands[0]] = pop()
        elif opcode == "JMP":
            pc = operands[0]
        elif opcode == "JZ":
            if pop() == 0:
                pc = operands[0]
        elif opcode == "PRINT":
            value = pop()
            if operands[0] == "bool":
                write("true" if value else "false")
            else:
                write(str(value))
        elif opcode == "NOT":
            stack.append(int(not pop()))
        else:
            # The most recently pushed value is the right operand.
            right = pop()
            left = pop()
            stack.append(int(BINARY[opcode](left, right)))

    raise ValueError("bytecode ended without HALT")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("bytecode", type=Path)
    args = parser.parse_args()
    try:
        execute(json.loads(args.bytecode.read_text(encoding="utf-8")))
    except (ValueError, OSError) as error:
        print(f"VM error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
