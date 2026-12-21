"""Turn the hash-chained event log into incident reports."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Iterable

_SEVERITY_RANK = {"none": 0, "low": 1, "medium": 2, "high": 3}


@dataclass
class Incident:
    incident_id: int
    severity: str
    events: list[dict] = field(default_factory=list)
    reasons: list[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "incident_id": self.incident_id,
            "severity": self.severity,
            "events": self.events,
            "reasons": self.reasons,
        }


def build_incidents(entries: Iterable[dict], gap: int = 1) -> list[Incident]:
    """Group flagged/blocked entries into incidents.

    ``gap`` = how many consecutive benign actions may sit inside one incident
    before a new incident starts.
    """
    incidents: list[Incident] = []
    current: Incident | None = None
    quiet = 0
    for entry in entries:
        event = entry.get("event", {})
        decision = event.get("decision", {})
        action = event.get("action", {})
        severity = decision.get("severity", "none")
        if decision.get("verdict") in ("flag", "block"):
            if current is None or quiet > gap:
                current = Incident(len(incidents) + 1, severity)
                incidents.append(current)
            quiet = 0
            if _SEVERITY_RANK.get(severity, 0) > _SEVERITY_RANK.get(current.severity, 0):
                current.severity = severity
            current.events.append(action)
            for reason in decision.get("reasons", []):
                if reason not in current.reasons:
                    current.reasons.append(reason)
        else:
            quiet += 1
    return incidents


def render_markdown(incident: Incident) -> str:
    lines = [f"## Incident {incident.incident_id} - severity: {incident.severity.upper()}", ""]
    for action in incident.events:
        lines.append(
            f"- {action.get('timestamp')}  step {action.get('step_id')}: "
            f"{action.get('tool')} -> {action.get('target')}"
        )
    if incident.reasons:
        lines += ["", "**Why it was flagged:**"] + [f"- {r}" for r in incident.reasons]
    lines += [
        "",
        "**Recommendation:** review the agent's mission scope, rotate any credentials it "
        "could reach, and treat the affected files as untrusted.",
        "",
    ]
    return "\n".join(lines)
