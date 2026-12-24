"""MCP stdio proxy: relays JSON-RPC between the agent and the tools server,
intercepting tools/call to normalize, decide and log every action."""
from __future__ import annotations

import json
import subprocess
import sys
from typing import Any, TextIO

from .action import normalize
from .judge import combine
from .logchain import LogChain
from .policy import PolicyEngine


class Proxy:
    def __init__(
        self,
        upstream_cmd: list[str],
        policy: PolicyEngine,
        chain: LogChain,
        judge=None,
        prefilter=None,
        mission: str = "",
        agent_in: TextIO | None = None,
        agent_out: TextIO | None = None,
    ):
        self.upstream_cmd = upstream_cmd
        self.policy = policy
        self.chain = chain
        self.judge = judge
        self.prefilter = prefilter
        self.mission = mission
        self.agent_in = agent_in or sys.stdin
        self.agent_out = agent_out or sys.stdout
        self.step = 0

    def _send(self, message: dict[str, Any]) -> None:
        self.agent_out.write(json.dumps(message) + "\n")
        self.agent_out.flush()

    def run(self) -> int:
        proc = subprocess.Popen(
            self.upstream_cmd,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            text=True,
            bufsize=1,
        )
        assert proc.stdin is not None and proc.stdout is not None
        try:
            for line in self.agent_in:
                line = line.strip()
                if not line:
                    continue
                try:
                    message = json.loads(line)
                except json.JSONDecodeError:
                    proc.stdin.write(line + "\n")
                    proc.stdin.flush()
                    continue

                if message.get("method") == "tools/call":
                    self.step += 1
                    params = message.get("params") or {}
                    action = normalize(
                        params.get("name", "?"),
                        params.get("arguments") or {},
                        self.step,
                    )
                    decision = self.policy.evaluate(action)
                    judgement_data = None
                    judgements = {}
                    if decision.verdict != "block" and self.prefilter is not None:
                        pre = self.prefilter.judge(self.mission, action)
                        if pre is not None:
                            decision = combine(decision, pre)
                            judgements["prefilter"] = pre.to_dict()
                            judgement_data = pre.to_dict()
                    if decision.verdict != "block" and self.judge is not None:
                        judgement = self.judge.judge(self.mission, action)
                        if judgement is not None:
                            decision = combine(decision, judgement)
                            judgements["llm"] = judgement.to_dict()
                            judgement_data = judgement.to_dict()
                    self.chain.append(
                        {
                            "action": action.to_dict(),
                            "decision": decision.to_dict(),
                            "judgement": judgement_data,
                            "judgements": judgements or None,
                        }
                    )
                    if decision.verdict == "block":
                        self._send(
                            {
                                "jsonrpc": "2.0",
                                "id": message.get("id"),
                                "error": {
                                    "code": -32000,
                                    "message": "blocked by Agent Blackbox: "
                                    + "; ".join(decision.reasons),
                                },
                            }
                        )
                        continue

                proc.stdin.write(line + "\n")
                proc.stdin.flush()
                response = proc.stdout.readline()
                if response:
                    self.agent_out.write(response)
                    self.agent_out.flush()
        finally:
            proc.terminate()
        return 0
