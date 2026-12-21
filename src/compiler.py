"""Evaluate syntax trees and resolve compile-time constants."""
from copy import deepcopy

from lark import Transformer
from lark.exceptions import VisitError

from src.parser import parse


class ConfigError(ValueError):
    """Invalid constant or mapping."""


class Evaluator(Transformer):
    """Evaluate declarations in source order."""

    def __init__(self):
        """Start with an empty symbol table."""
        super().__init__()
        self.constants = {}

    def number(self, items):
        """Convert a decimal token to an integer."""
        return int(items[0])

    def array(self, items):
        """Build an array."""
        return list(items)

    def pair(self, items):
        """Build a mapping entry."""
        return str(items[0]), items[1]

    def mapping(self, items):
        """Build a dictionary, rejecting duplicate keys."""
        result = {}
        for name, value in items:
            if name in result:
                raise ConfigError(f"Duplicate key: {name}")
            result[name] = value
        return result

    def declaration(self, items):
        """Store a constant without emitting it."""
        value, name = items
        if name in self.constants:
            raise ConfigError(f"Duplicate constant: {name}")
        self.constants[str(name)] = value

    def reference(self, items):
        """Resolve an already declared constant."""
        name = str(items[0])
        if name not in self.constants:
            raise ConfigError(f"Unknown constant: {name}")
        return deepcopy(self.constants[name])

    def start(self, items):
        """Return the final configuration value."""
        return items[-1]


def compile_config(text):
    """Parse and evaluate a configuration document."""
    try:
        return Evaluator().transform(parse(text))
    except VisitError as error:
        raise error.orig_exc from error
