"""Optional fine-tuned pre-screen for the semantic judge (e.g. an Adaption model).

Runs before the LLM judge and follows the same contract: it can only escalate
the rule decision, because merging goes through judge.combine() which never
downgrades. Configure with ADAPTION_BASE_URL, ADAPTION_API_KEY and
ADAPTION_MODEL; without them the prefilter is disabled and costs nothing.

Why it exists: a small fine-tuned classifier is fast and keeps a semantic
layer available when no frontier-model key is configured. When the LLM judge
is configured too, it still runs afterwards - the prefilter only saves it work
if it already blocked the action.
"""
from __future__ import annotations

import os

from .action import Action
from .judge import Judgement, LlmJudge


class Prefilter:
    def __init__(self, base_url=None, api_key=None, model=None, timeout: int | None = None):
        if timeout is None:
            timeout = int(os.environ.get("ADAPTION_TIMEOUT", "10"))
        self._judge = LlmJudge(
            base_url=base_url, api_key=api_key, model=model, timeout=timeout, env_prefix="ADAPTION"
        )

    @property
    def available(self) -> bool:
        return self._judge.available

    @property
    def last_error(self) -> str | None:
        return self._judge.last_error

    def judge(self, mission: str, action: Action) -> Judgement | None:
        return self._judge.judge(mission, action)
