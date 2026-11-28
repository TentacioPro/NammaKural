"""Global Safety Interrupts: Deterministic P0/P1 table + async semantic hazard hook.

Implements Pillar 7 (Concept #51):
- Runs on EVERY turn across ALL states (including confirmation and digression)
- Immediately routes life-safety hazards to verified emergency numbers from Locale Pack
"""

from __future__ import annotations

import asyncio
from dataclasses import dataclass
from typing import Any, Callable, Coroutine, Dict, List, Optional


@dataclass(frozen=True)
class SafetyVerdict:
    triggered: bool
    priority: str = "NONE"  # NONE | P0 | P1
    rule_code: str = ""
    emergency_number: str = ""
    spoken_response: str = ""
    matched_keyword: str = ""


class SafetyGuard:
    def __init__(
        self,
        locale_cfg: Dict[str, Any],
        async_hazard_hook: Optional[Callable[[str], Coroutine[Any, Any, Optional[SafetyVerdict]]]] = None,
    ) -> None:
        self.rules: List[Dict[str, Any]] = list(locale_cfg.get("emergency_rules", []))
        self.async_hazard_hook = async_hazard_hook

    def check_deterministic(self, text: str) -> SafetyVerdict:
        lowered = (text or "").lower()
        for rule in self.rules:
            for kw in rule.get("keywords", []):
                if kw.lower() in lowered:
                    return SafetyVerdict(
                        triggered=True,
                        priority=rule.get("priority", "P0"),
                        rule_code=rule.get("code", "P0_EMERGENCY"),
                        emergency_number=rule.get("emergency_number", "112"),
                        spoken_response=rule.get(
                            "spoken_response",
                            "This sounds like an emergency. Please hang up and call emergency services immediately.",
                        ),
                        matched_keyword=kw,
                    )
        return SafetyVerdict(triggered=False)

    async def evaluate(self, text: str) -> SafetyVerdict:
        verdict = self.check_deterministic(text)
        if verdict.triggered:
            return verdict
        if self.async_hazard_hook is not None:
            try:
                async_verdict = await asyncio.wait_for(self.async_hazard_hook(text), timeout=0.35)
                if async_verdict and async_verdict.triggered:
                    return async_verdict
            except asyncio.TimeoutError:
                pass
        return verdict
