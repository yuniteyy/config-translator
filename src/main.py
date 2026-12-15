"""Command-line interface for YAML translation."""
import argparse
from pathlib import Path
import sys

from lark.exceptions import UnexpectedInput
import yaml

from src.compiler import compile_config


def main(argv=None):
    """Read an input file and write YAML to standard output."""
    parser = argparse.ArgumentParser(description="Variant 14 to YAML")
    parser.add_argument("-i", "--input", required=True, type=Path)
    args = parser.parse_args(argv)
    try:
        value = compile_config(args.input.read_text(encoding="utf-8-sig"))
        output = yaml.safe_dump(value, allow_unicode=True, sort_keys=False)
    except (OSError, ValueError, UnexpectedInput) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    print(output, end="")
    return 0


if __name__ == "__main__":
    sys.exit(main())
