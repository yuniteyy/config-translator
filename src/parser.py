"""Grammar and syntax analysis for variant 14."""
from lark import Lark

GRAMMAR = r"""
start: declaration* value
declaration: value "->" NAME
?value: NUMBER -> number
      | array | mapping | reference
array: "[" [value ("," value)*] "]"
mapping: "{" pair* "}"
pair: NAME ":" value ";"
reference: "|" NAME "|"
NAME: /[a-zA-Z][_a-zA-Z0-9]*/
NUMBER: /\d+/
COMMENT: /(?m:^[ \t]*C(?:[ \t][^\n]*)?(?=\r?$))/
BLOCK: /(?s:=begin\b.*?=end\b)/
%import common.WS
%ignore WS
%ignore COMMENT
%ignore BLOCK
"""
PARSER = Lark(GRAMMAR, parser="lalr", maybe_placeholders=False)


def parse(text):
    """Return a syntax tree or raise a Lark syntax error."""
    return PARSER.parse(text)
