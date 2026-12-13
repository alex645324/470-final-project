"""Generate stack-machine instructions from a checked AST."""

from syntax import Assign, Binary, Block, Decl, If, Literal, Name, Print, Unary, While


OPCODES = {
    "+": "ADD", "-": "SUB", "*": "MUL",
    "<": "LT", ">": "GT", "<=": "LE", ">=": "GE",
    "==": "EQ", "!=": "NE", "and": "AND", "or": "OR",
}


class Generator:
    def __init__(self):
        self.code = []

    def generate(self, program, slot_count):
        for statement in program.statements:
            self.statement(statement)
        self.emit("HALT")
        return {"slots": slot_count, "code": self.code}

    def emit(self, opcode, *operands):
        self.code.append((opcode, *operands))
        return len(self.code) - 1

    def patch(self, jump):
        # The next instruction will be the forward jump's destination.
        self.code[jump] = (self.code[jump][0], len(self.code))

    def statement(self, node):
        if isinstance(node, Decl):
            self.emit("PUSH", 0)
            self.emit("STORE", node.slot)
        elif isinstance(node, Assign):
            self.expression(node.value)
            self.emit("STORE", node.slot)
        elif isinstance(node, Print):
            self.expression(node.value)
            self.emit("PRINT", node.value_type)
        elif isinstance(node, Block):
            for statement in node.statements:
                self.statement(statement)
        elif isinstance(node, If):
            self.expression(node.condition)
            false_jump = self.emit("JZ", None)
            self.statement(node.then_block)
            if node.else_block is None:
                self.patch(false_jump)
            else:
                end_jump = self.emit("JMP", None)
                self.patch(false_jump)
                self.statement(node.else_block)
                self.patch(end_jump)
        elif isinstance(node, While):
            test = len(self.code)
            self.expression(node.condition)
            exit_jump = self.emit("JZ", None)
            self.statement(node.body)
            self.emit("JMP", test)
            self.patch(exit_jump)

    def expression(self, node):
        if isinstance(node, Literal):
            self.emit("PUSH", node.value)
        elif isinstance(node, Name):
            self.emit("LOAD", node.slot)
        elif isinstance(node, Unary):
            self.expression(node.operand)
            self.emit("NOT")
        elif isinstance(node, Binary):
            self.expression(node.left)
            self.expression(node.right)
            self.emit(OPCODES[node.operator])


def format_bytecode(bytecode):
    return "\n".join(
        f"{index:04d}  " + " ".join(map(str, instruction))
        for index, instruction in enumerate(bytecode["code"])
    )
