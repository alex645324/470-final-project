"""Resolve names to storage slots and check Tiny types."""

from dataclasses import dataclass

from diagnostics import TinyError
from syntax import Assign, Binary, Block, Decl, If, Literal, Name, Print, Unary, While


@dataclass(frozen=True)
class Symbol:
    kind: str
    slot: int


class Analyzer:
    def __init__(self):
        self.scopes = [{}]
        self.slot_count = 0

    def check(self, program):
        for statement in program.statements:
            self.statement(statement)
        return self.slot_count

    def fail(self, node, message):
        raise TinyError("Semantic", node.line, message)

    def resolve(self, node):
        for scope in reversed(self.scopes):
            if node.name in scope:
                symbol = scope[node.name]
                node.slot = symbol.slot
                return symbol.kind
        self.fail(node, f"undeclared variable {node.name!r}")

    def statement(self, node):
        if isinstance(node, Decl):
            scope = self.scopes[-1]
            if node.name in scope:
                self.fail(node, f"duplicate declaration of {node.name!r}")
            node.slot = self.slot_count
            scope[node.name] = Symbol(node.kind, node.slot)
            self.slot_count += 1
        elif isinstance(node, Assign):
            expected = self.resolve(node)
            actual = self.expression(node.value)
            if expected != actual:
                self.fail(node, f"cannot assign {actual} to {expected} variable {node.name!r}")
        elif isinstance(node, Print):
            node.value_type = self.expression(node.value)
        elif isinstance(node, Block):
            self.scopes.append({})
            for statement in node.statements:
                self.statement(statement)
            self.scopes.pop()
        elif isinstance(node, (If, While)):
            actual = self.expression(node.condition)
            if actual != "bool":
                keyword = "if" if isinstance(node, If) else "while"
                self.fail(node, f"{keyword} condition must be bool, got {actual}")
            if isinstance(node, While):
                self.statement(node.body)
            else:
                self.statement(node.then_block)
                if node.else_block is not None:
                    self.statement(node.else_block)

    def expression(self, node):
        if isinstance(node, Literal):
            return node.kind
        if isinstance(node, Name):
            return self.resolve(node)
        if isinstance(node, Unary):
            actual = self.expression(node.operand)
            if actual != "bool":
                self.fail(node, f"operator 'not' needs bool, got {actual}")
            return "bool"

        left = self.expression(node.left)
        right = self.expression(node.right)
        operator = node.operator
        if operator in ("==", "!="):
            if left != right:
                self.fail(node, f"operator {operator!r} needs matching types, got {left} and {right}")
            return "bool"

        expected = "bool" if operator in ("and", "or") else "int"
        if left != expected or right != expected:
            self.fail(node, f"operator {operator!r} needs {expected} and {expected}, got {left} and {right}")
        return "int" if operator in ("+", "-", "*") else "bool"
