"""PLY lexer for Tiny source code."""

from dataclasses import dataclass

from diagnostics import TinyError
from ply import lex


@dataclass(frozen=True)
class Token:
    kind: str
    value: str
    line: int

    def __str__(self):
        return f"{self.line:>3}  {self.kind:<8} {self.value!r}"


keywords = {
    word: word.upper()
    for word in "int bool true false if else while print and or not".split()
}
tokens = ("NUM", "ID", "REL", "ADD", "MUL") + tuple(keywords.values())
literals = "=(){};"
t_ignore = " \t\r"
t_REL = r"==|!=|<=|>=|<|>"
t_ADD = r"[+-]"
t_MUL = r"\*"
t_NUM = r"[0-9]+"


def t_ID(token):
    r"[A-Za-z_][A-Za-z0-9_]*"
    token.type = keywords.get(token.value, "ID")
    return token


def t_comment(token):
    r"//[^\n]*"


def t_newline(token):
    r"\n+"
    token.lexer.lineno += len(token.value)


def t_error(token):
    raise TinyError("Lexical", token.lineno, f"invalid character {token.value[0]!r}")


def scan(source):
    lexer = lex.lex()
    lexer.input(source.replace("\r\n", "\n").replace("\r", "\n"))
    result = [Token(token.type, token.value, token.lineno) for token in lexer]
    result.append(Token("EOF", "", lexer.lineno))
    return result
