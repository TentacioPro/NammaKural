"""Pluggable Reasoning / LLM Adapters (Natural Tier-0 CPU Conversational Planner + Tier-1/2 OpenAI-Compatible Fast Path).

Both Tier-0 and Tier-1/2 treat the Mission State Card strictly as a gentle compass—acknowledging
what the caller actually shared, adapting to sentiment, and avoiding repetitive or robotic phrasing.
"""

from __future__ import annotations

import json
from typing import Any, Dict, List, Optional

import httpx

from backend.core.contracts import AgentStep, LLMAdapter


_DEFAULT_ACKS = [
    "Got it, thanks.",
    "Thanks for letting me know.",
    "Alright, I've noted that down.",
    "Makes sense, thank you.",
    "Sure thing, I have that.",
]


class LocalTemplatePlannerLLM(LLMAdapter):
    """Zero-key CPU conversational planner that adapts naturally to context, sentiment, and fallbacks."""

    async def plan_turn(
        self,
        system_prompt: str,
        mission_state_card: Dict[str, Any],
        redacted_user_text: str,
        allowed_tools: List[str],
        epoch: int,
    ) -> AgentStep:
        acks: List[str] = mission_state_card.get("natural_acknowledgements") or _DEFAULT_ACKS
        recent = set(mission_state_card.get("recent_openers", []))
        opener = next((a for a in acks if a not in recent), acks[0])

        goal = mission_state_card.get("suggested_next_goal", "")
        prompt_hint = mission_state_card.get("next_prompt", "How can I help you today?")
        was_fallback = bool(mission_state_card.get("was_fallback", False))
        just_updated: List[str] = mission_state_card.get("just_updated_keys", [])
        filled = mission_state_card.get("filled_slots", {})
        sentiment = mission_state_card.get("caller_sentiment", "neutral")
        is_critical = goal in ("confirm_draft", "contact_phone")

        if goal == "seal_draft":
            display = prompt_hint
        elif was_fallback:
            # Already naturally phrased by FlowEngine's rotating fallback pool
            display = prompt_hint
        elif just_updated:
            # Ground the acknowledgement in what the caller actually shared (feels human, not robotic)
            context_ack = opener
            if "category" in just_updated and filled.get("category"):
                cat_nice = str(filled["category"]).replace("_", " ")
                context_ack = f"Thanks—I've noted this as a {cat_nice} issue."
            elif "location_address" in just_updated and filled.get("location_address"):
                context_ack = f"Got it, {filled['location_address']}."
            elif sentiment == "urgent_distress":
                context_ack = "I understand this is urgent—I've noted that right away."
            display = f"{context_ack} {prompt_hint}"
        else:
            display = prompt_hint

        return AgentStep(
            display_text=display,
            tts_text=display,
            tool_calls=(),
            state_patch={"opener_used": opener},
            is_critical_readback=is_critical,
            epoch=epoch,
        )


class OpenAICompatibleFastLLM(LLMAdapter):
    """Tier-1 / Tier-2 adapter for Gemma 4 E2B, Sarvam, Gemini, or any OpenAI-compatible fast server."""

    def __init__(
        self,
        base_url: str,
        model: str,
        api_key: str = "",
        timeout_ms: int = 4000,
        fallback: Optional[LLMAdapter] = None,
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.api_key = api_key
        self.timeout_s = timeout_ms / 1000.0
        self.fallback = fallback or LocalTemplatePlannerLLM()

    async def plan_turn(
        self,
        system_prompt: str,
        mission_state_card: Dict[str, Any],
        redacted_user_text: str,
        allowed_tools: List[str],
        epoch: int,
    ) -> AgentStep:
        if not self.base_url:
            return await self.fallback.plan_turn(
                system_prompt, mission_state_card, redacted_user_text, allowed_tools, epoch
            )

        headers = {"Content-Type": "application/json"}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"

        # Prefix-cache-friendly layout: byte-identical static system prompt first, soft compass card at tail
        compact_card = {
            k: v
            for k, v in mission_state_card.items()
            if k not in ("natural_acknowledgements",)
        }
        payload: Dict[str, Any] = {
            "model": self.model,
            "reasoning_effort": "none",
            "temperature": 0.35,
            "max_tokens": 130,
            "messages": [
                {"role": "system", "content": system_prompt},
                {
                    "role": "user",
                    "content": (
                        f"COMPASS_STATE: {json.dumps(compact_card, sort_keys=True)}\n"
                        f"CALLER_SAID: {redacted_user_text}\n"
                        "Reply naturally in 1-2 short spoken sentences. Acknowledge the caller warmly, avoid repeating recent_openers, and gently guide toward one missing goal if needed."
                    ),
                },
            ],
        }
        try:
            async with httpx.AsyncClient(timeout=self.timeout_s) as client:
                resp = await client.post(f"{self.base_url}/chat/completions", headers=headers, json=payload)
                resp.raise_for_status()
                data = resp.json()
                text = data["choices"][0]["message"]["content"].strip()
                return AgentStep(
                    display_text=text,
                    tts_text=text,
                    is_critical_readback=(mission_state_card.get("suggested_next_goal") == "confirm_draft"),
                    epoch=epoch,
                )
        except Exception:
            return await self.fallback.plan_turn(
                system_prompt, mission_state_card, redacted_user_text, allowed_tools, epoch
            )


def generate_formal_petition(slots: Dict[str, Any], case_id: str, draft_revision: int) -> str:
    """Two-register split: generates a formal officer-ready petition dynamically from any filled slots."""
    category = str(slots.get("category", "general_grievance")).replace("_", " ").title()
    extra_lines = [
        f"{k.replace('_', ' ').title()}: {v}"
        for k, v in slots.items()
        if k not in {"caller_name", "contact_phone", "location_address", "jurisdiction", "category", "target_agency", "issue_description"}
    ]
    extra_block = ("\n" + "\n".join(extra_lines)) if extra_lines else ""
    return (
        f"OFFICIAL CITIZEN GRIEVANCE PETITION\n"
        f"Case Reference: {case_id} (Draft Revision {draft_revision})\n"
        f"To: {slots.get('target_agency', 'Concerned Municipal Department')}\n"
        f"Jurisdiction: {slots.get('jurisdiction', 'Unspecified')}\n"
        f"Category: {category}\n"
        f"Location: {slots.get('location_address', 'Unspecified')}\n"
        f"Complainant: {slots.get('caller_name', 'Unspecified')} | Contact: {slots.get('contact_phone', 'Unspecified')}"
        f"{extra_block}\n\n"
        f"Subject: Request for prompt resolution of {category.lower()} issue at {slots.get('location_address', 'reported site')}.\n\n"
        f"Details of Grievance:\n"
        f"{slots.get('issue_description', 'No additional description provided.')}\n\n"
        f"Respectfully submitted for inspection and corrective action."
    )
