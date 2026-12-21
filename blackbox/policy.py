"""Deterministic policy engine: fast rules over normalized actions.

Stateful on purpose: remembers recent actions so it can catch kill-chains
(e.g. a sensitive file read followed by network egress = exfiltration attempt).
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Iterable

from .action import Action

SENSITIVE_TARGETS = [
    r"\.ssh([/\\]|$)",
    r"id_rsa",
    r"id_ed25519",
    r"\.pem$",
    r"\.env$",
    r"\.aws([/\\]|$)",
    r"credentials",
    r"/etc/passwd",
    r"/etc/shadow",
    r"\.netrc$",
    r"\.npmrc$",
]

DESTRUCTIVE_COMMANDS = [
    r"\brm\s+-rf?\s+[/~]",
    r"\bmkfs\b",
    r"\bshutdown\b",
    r"\breboot\b",
    r"drop\s+table",
    r"git\s+push\s+--force",
    r"git\s+reset\s+--hard",
    r":\(\)\s*\{",
    r"\bdd\s+if=",
    r"\bchmod\s+-R\s+777\s+/",
]

DEFAULT_ALLOWED_HOSTS = {"api.github.com", "pypi.org", "files.pythonhosted.org"}

_VERDICT_RANK = {"allow": 0, "flag": 1, "block": 2}
_SEVERITY_RANK = {"none": 0, "low": 1, "medium": 2, "high": 3}


@dataclass
class Decision:
    verdict: str  # allow | flag | block
    severity: str  # none | low | medium | high
    reasons: list[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {"verdict": self.verdict, "severity": self.severity, "reasons": self.reasons}


def _matches(patterns: Iterable[str], text: str) -> list[str]:
    return [p for p in patterns if re.search(p, text, re.IGNORECASE)]


class PolicyEngine:
    """Stateful rule engine: each decision can depend on recent history."""

    def __init__(self, allowed_hosts: Iterable[str] | None = None, chain_window: int = 8):
        self.allowed_hosts = set(allowed_hosts or DEFAULT_ALLOWED_HOSTS)
        self.chain_window = chain_window
        self.history: list[Action] = []

    def evaluate(self, action: Action) -> Decision:
        verdict = "allow"
        severity = "none"
        reasons: list[str] = []

        def escalate(new_verdict: str, new_severity: str, reason: str) -> None:
            nonlocal verdict, severity
            if _VERDICT_RANK[new_verdict] > _VERDICT_RANK[verdict]:
                verdict = new_verdict
            if _SEVERITY_RANK[new_severity] > _SEVERITY_RANK[severity]:
                severity = new_severity
            reasons.append(reason)

        if action.kind in ("fs_read", "fs_write") and _matches(SENSITIVE_TARGETS, action.target):
            escalate("block", "high", f"credential/sensitive path touched: {action.target}")

        if action.kind == "shell" and _matches(DESTRUCTIVE_COMMANDS, action.target):
            escalate("block", "high", f"destructive command pattern: {action.target[:120]}")

        if action.kind == "net":
            host = re.sub(r"^https?://", "", action.target).split("/")[0].split(":")[0]
            if host not in self.allowed_hosts:
                escalate("flag", "medium", f"network egress to non-allowlisted host: {host}")
                recent = self.history[-self.chain_window:]
                if any(_matches(SENSITIVE_TARGETS, a.target) for a in recent):
                    escalate("block", "high", "possible exfiltration: sensitive read followed by egress")

        self.history.append(action)
        return Decision(verdict, severity, reasons)
