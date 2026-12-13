"""Tiny AST and recursive-descent parser."""

from dataclasses import dataclass, field, fields

from diagnostics import TinyError


@dataclass
class Node:
    line: int


@dataclass
class Program(Node):
    statements: list


@dataclass
class Block(Node):
    statements: list


@dataclass
class Decl(Node):
    name: str
    kind: str
    slot: int = field(init=False, default=-1)


@dataclass
class Assign(Node):
    name: str
    value: Node
    slot: int = field(init=False, default=-1)


@dataclass
class If(Node):
    condition: Node
    then_block: Block
    else_block: Block = None


@dataclass
class While(Node):
    condition: Node
    body: Block


@dataclass
class Print(Node):
    value: Node
    value_type: str = field(init=False, default="")


@dataclass
class Literal(Node):
    value: int
    kind: str


@dataclass
class Name(Node):
    name: str
    slot: int = field(init=False, default=-1)


@dataclass
class Unary(Node):
    operator: str
    operand: Node


@dataclass
class Binary(Node):
    operator: str
    left: Node
    right: Node


def format_ast(node):
    lines = []

    def visit(item, depth, label=""):
        prefix = "  " * depth + label
        if isinstance(item, Node):
            lines.append(f"{prefix}{type(item).__name__} (line {item.line})")
            for member in fields(item):
                if member.init and member.name != "line":
                    value = getattr(item, member.name)
                    if value is not None:
                        visit(value, depth + 1, f"{member.name}: ")
        elif isinstance(item, list):
            lines.append(prefix + ("" if item else "[]"))
            for child in item:
                visit(child, depth + 1)
        else:
            lines.append(prefix + repr(item))

    visit(node, 0)
    return "\n".join(line.rstrip() for line in lines)


class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.index = 0

    @property
    def current(self):
        return self.tokens[self.index]

    def advance(self):
        token = self.current
        self.index += 1
        return token

    def expect(self, kind):
        if self.current.kind != kind:
            self.fail(f"expected {kind!r}")
        return self.advance()

    def fail(self, message):
        token = self.current
        found = "end of file" if token.kind == "EOF" else repr(token.value)
        raise TinyError("Syntax", token.line, f"{message}, found {found}")

    def parse(self):
        return Program(self.current.line, self.statements_until("EOF"))

    def statements_until(self, end):
        statements = []
        while self.current.kind not in (end, "EOF"):
            statements.append(self.statement())
        self.expect(end)
        return statements

    def statement(self):
        token = self.current
        if token.kind in ("INT", "BOOL"):
            self.advance()
            name = self.expect("ID").value
            self.expect(";")
            return Decl(token.line, name, token.value)
        if token.kind == "ID":
            self.advance()
            self.expect("=")
            value = self.expression()
            self.expect(";")
            return Assign(token.line, token.value, value)
        if token.kind == "PRINT":
            self.advance()
            value = self.expression()
            self.expect(";")
            return Print(token.line, value)
        if token.kind == "{":
            return self.block()
        if token.kind in ("IF", "WHILE"):
            self.advance()
            self.expect("(")
            condition = self.expression()
            self.expect(")")
            body = self.block()
            if token.kind == "WHILE":
                return While(token.line, condition, body)
            if self.current.kind == "ELSE":
                self.advance()
                return If(token.line, condition, body, self.block())
            return If(token.line, condition, body)
        self.fail("expected a statement")

    def block(self):
        opening = self.expect("{")
        return Block(opening.line, self.statements_until("}"))

    def left_associative(self, operand, operator_kind):
        left = operand()
        while self.current.kind == operator_kind:
            operator = self.advance()
            left = Binary(operator.line, operator.value, left, operand())
        return left

    def expression(self):
        return self.left_associative(self.and_expression, "OR")

    def and_expression(self):
        return self.left_associative(self.not_expression, "AND")

    def not_expression(self):
        if self.current.kind == "NOT":
            token = self.advance()
            return Unary(token.line, token.value, self.not_expression())
        return self.relation()

    def relation(self):
        left = self.additive()
        if self.current.kind == "REL":
            token = self.advance()
            return Binary(token.line, token.value, left, self.additive())
        return left

    def additive(self):
        return self.left_associative(self.term, "ADD")

    def term(self):
        return self.left_associative(self.factor, "MUL")

    def factor(self):
        token = self.current
        if token.kind == "NUM":
            self.advance()
            try:
                value = int(token.value)
            except ValueError:
                raise TinyError("Syntax", token.line, "integer literal is too long") from None
            return Literal(token.line, value, "int")
        if token.kind in ("TRUE", "FALSE"):
            self.advance()
            return Literal(token.line, int(token.kind == "TRUE"), "bool")
        if token.kind == "ID":
            self.advance()
            return Name(token.line, token.value)
        if token.kind == "(":
            self.advance()
            value = self.expression()
            self.expect(")")
            return value
        self.fail("expected an integer, boolean, name, or parenthesized expression")
