"""CLI: python -m prompt_var_check template.txt vars.json"""
import json
import sys

from . import check


def main(argv=None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) != 2:
        print("usage: python -m prompt_var_check <template.txt> <vars.json>")
        return 2
    with open(argv[0], encoding="utf-8") as f:
        template = f.read()
    with open(argv[1], encoding="utf-8") as f:
        variables = json.load(f)
    result = check(template, variables)
    print(result.summary())
    return 0 if result.ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
