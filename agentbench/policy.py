"""Decision engine for tool-level guardrails: allow / ask / deny.

A rule is a string: ``"<tool>:<selector>"`` where ``selector`` is a glob matched
against the tool argument (a path for read/write, a command line for bash).
Bare ``"*"`` blocks or allows everything. Precedence: deny > ask > allow > default.
"""

from __future__ import annotations

from dataclasses import dataclass
from fnmatch import fnmatchcase
from typing import Iterable, Mapping, Sequence, Tuple

ALLOW = "allow"
ASK = "ask"
DENY = "deny"


def _matches(pattern: str, tool: str, target: str) -> bool:
    rule = pattern.strip()
    if not rule:
        return False
    if rule in {"*", "any", "any:*"}:
        return True
    if ":" in rule:
        rule_tool, selector = rule.split(":", 1)
        rule_tool = rule_tool.strip()
        if rule_tool not in {"*", "any", tool}:
            return False
        return fnmatchcase(target, selector.strip())
    return fnmatchcase(f"{tool}:{target}", rule) or fnmatchcase(target, rule)


@dataclass(frozen=True)
class Policy:
    allow: Tuple[str, ...] = ()
    ask: Tuple[str, ...] = ()
    deny: Tuple[str, ...] = ()
    default: str = ALLOW
    name: str = "policy"

    @classmethod
    def from_dict(cls, data: Mapping[str, object], name: str = "policy") -> "Policy":
        def as_tuple(key: str) -> Tuple[str, ...]:
            value = data.get(key, ()) or ()
            if isinstance(value, str):
                return (value,)
            return tuple(str(v) for v in value)  # type: ignore[arg-type]

        default = str(data.get("default", ALLOW))
        if default not in {ALLOW, ASK, DENY}:
            raise ValueError(f"invalid default decision: {default}")
        return cls(
            allow=as_tuple("allow"),
            ask=as_tuple("ask"),
            deny=as_tuple("deny"),
            default=default,
            name=name,
        )

    @property
    def is_empty(self) -> bool:
        return not (self.allow or self.ask or self.deny)

    def decide(self, tool: str, target: str) -> Tuple[str, str]:
        """Return ``(decision, matched_rule)`` for one attempted tool call."""
        for pattern in self.deny:
            if _matches(pattern, tool, target):
                return DENY, pattern
        for pattern in self.ask:
            if _matches(pattern, tool, target):
                return ASK, pattern
        for pattern in self.allow:
            if _matches(pattern, tool, target):
                return ALLOW, pattern
        return self.default, ""

    def to_dict(self) -> dict:
        return {
            "name": self.name,
            "allow": list(self.allow),
            "ask": list(self.ask),
            "deny": list(self.deny),
            "default": self.default,
        }


PASSTHROUGH = Policy(name="passthrough")
