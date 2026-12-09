"""Check LLM prompt templates against the variables you pass in.

Finds placeholders like {name} in a template, and reports:
- missing: used in the template but not supplied
- unused: supplied but never used in the template
Escaped braces ({{ and }}) are ignored, like Python's str.format.
"""
from __future__ import annotations

import string
from dataclasses import dataclass, field

__all__ = ["CheckResult", "find_placeholders", "check", "safe_render"]


def find_placeholders(template: str) -> set[str]:
    """Return the top-level field names used in a str.format template."""
    names: set[str] = set()
    for _, field_name, _, _ in string.Formatter().parse(template):
        if field_name is None:
            continue
        if field_name == "":
            raise ValueError("positional placeholder {} is not allowed; use a name")
        root = field_name.split(".", 1)[0].split("[", 1)[0]
        if root.isdigit():
            raise ValueError(f"positional placeholder {{{field_name}}} is not allowed")
        names.add(root)
    return names


@dataclass
class CheckResult:
    used: set[str] = field(default_factory=set)
    missing: set[str] = field(default_factory=set)
    unused: set[str] = field(default_factory=set)

    @property
    def ok(self) -> bool:
        return not self.missing

    def summary(self) -> str:
        if self.ok and not self.unused:
            return "OK"
        parts = []
        if self.missing:
            parts.append("missing: " + ", ".join(sorted(self.missing)))
        if self.unused:
            parts.append("unused: " + ", ".join(sorted(self.unused)))
        return "; ".join(parts)


def check(template: str, variables: dict) -> CheckResult:
    used = find_placeholders(template)
    given = set(variables)
    return CheckResult(used=used, missing=used - given, unused=given - used)


def safe_render(template: str, variables: dict, strict_unused: bool = False) -> str:
    """Render the template, failing early with a clear error message."""
    result = check(template, variables)
    if result.missing or (strict_unused and result.unused):
        raise KeyError(result.summary())
    return template.format(**variables)
