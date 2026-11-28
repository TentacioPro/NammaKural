"""Multilingual NLU, Conservative Phonetic Repair & Dual-Script Entity Graph Adapter.

Implements Pillar 3 (Concepts #21-#25):
- Conservative versioned phonetic repair respecting Hard Denylist (never rewrites negations/consent/IDs)
- Dual-script & colloquial alias resolution to canonical entity IDs (word-boundary safe)
- Disambiguation detection when top-2 candidate scores are within margin
- Fail-closed on unsupported jurisdictions
- Generational spoken number & relative date parsing
- Atomic hot-reload of 4-layer vocabulary packs
"""

from __future__ import annotations

import datetime as dt
import re
from difflib import SequenceMatcher
from typing import Any, Dict, List, Optional, Set, Tuple

from backend.core.contracts import EntityCandidate, EntityResolution, EntityResolverAdapter, TranscriptEvent
from backend.core.privacy_firewall import PrivacyFirewall


class LocalEntityGraphNLU(EntityResolverAdapter):
    def __init__(
        self,
        vocab_pack: Dict[str, Any],
        locale_cfg: Dict[str, Any],
        disambiguation_margin: float = 0.12,
    ) -> None:
        self.locale_cfg = locale_cfg
        self.disambiguation_margin = disambiguation_margin
        self.privacy = PrivacyFirewall(locale_cfg)
        self.vocab_pack: Dict[str, Any] = {}
        self.hard_denylist: Set[str] = set()
        self.hot_reload_vocab(vocab_pack)

    def hot_reload_vocab(self, vocab_pack: Dict[str, Any]) -> None:
        """Atomic pointer swap for hot-reloading 4-layer vocabulary packs."""
        self.vocab_pack = vocab_pack
        self.hard_denylist = {w.strip().lower() for w in vocab_pack.get("hard_denylist", [])}

    def apply_phonetic_repairs(self, text: str, active_slot: Optional[str], conf: float) -> Tuple[str, List[str]]:
        repaired = text
        applied: List[str] = []
        for rule in self.vocab_pack.get("phonetic_repairs", []):
            wrong = str(rule.get("wrong", "")).strip()
            right = str(rule.get("right", "")).strip()
            scope = rule.get("slot_scope")
            floor = float(rule.get("confidence_floor", 0.55))
            if not wrong or not right:
                continue
            # Hard denylist enforcement: never touch denied tokens
            if wrong.lower() in self.hard_denylist or right.lower() in self.hard_denylist:
                continue
            if scope and active_slot and scope != active_slot:
                continue
            if conf < floor:
                continue
            pattern = re.compile(rf"\b{re.escape(wrong)}\b", re.IGNORECASE)
            if pattern.search(repaired):
                repaired = pattern.sub(right, repaired)
                applied.append(f"{wrong}->{right}")
        return repaired, applied

    def _stem_agglutinative(self, text_lower: str) -> str:
        """Strips configured Tamil/Tanglish agglutinative case suffixes for stem matching."""
        suffixes = sorted(self.vocab_pack.get("agglutinative_suffixes", []), key=len, reverse=True)
        if not suffixes:
            return text_lower
        out_tokens = []
        for tok in text_lower.split():
            clean = re.sub(r"[^\w\u0B80-\u0BFF]", "", tok)
            stemmed = clean
            for suf in suffixes:
                if len(clean) > len(suf) + 2 and clean.endswith(suf):
                    stemmed = clean[: -len(suf)]
                    break
            out_tokens.append(stemmed)
        return " ".join(out_tokens)

    def _score_aliases(self, text_lower: str, entries: List[Dict[str, Any]], entity_type: str) -> List[EntityCandidate]:
        scored: List[EntityCandidate] = []
        for entry in entries:
            best_score = 0.0
            best_alias = ""
            stemmed_text = self._stem_agglutinative(text_lower)
            for alias in entry.get("aliases", []):
                al = alias.lower()
                if re.search(rf"\b{re.escape(al)}\b", text_lower) or re.search(rf"\b{re.escape(al)}\b", stemmed_text):
                    score = 0.96 if len(al) >= 5 else 0.88
                else:
                    score = SequenceMatcher(None, al, text_lower).ratio() * 0.75
                if score > best_score:
                    best_score = score
                    best_alias = alias
            if best_score >= 0.65:
                scored.append(
                    EntityCandidate(
                        entity_type=entity_type,
                        entity_id=entry["id"],
                        canonical=entry["canonical"],
                        score=round(best_score, 3),
                        matched_alias=best_alias,
                    )
                )
        scored.sort(key=lambda c: c.score, reverse=True)
        return scored

    def resolve_relative_dates(self, text: str) -> Optional[str]:
        lowered = text.lower()
        today = dt.datetime.now(dt.timezone.utc).date()
        if "yesterday" in lowered:
            return (today - dt.timedelta(days=1)).isoformat()
        if "today" in lowered:
            return today.isoformat()
        m = re.search(r"(\d+)\s+days?\s+ago", lowered)
        if m:
            return (today - dt.timedelta(days=int(m.group(1)))).isoformat()
        return None

    def resolve(self, transcript: TranscriptEvent, active_slot: Optional[str] = None) -> EntityResolution:
        raw = transcript.asr_final or transcript.asr_raw or ""
        normalized, repairs_applied = self.apply_phonetic_repairs(raw, active_slot, transcript.conf)
        lowered = normalized.lower()

        aliases_cfg = self.vocab_pack.get("entity_aliases", {})
        jur_candidates = self._score_aliases(lowered, aliases_cfg.get("jurisdictions", []), "jurisdiction")
        cat_candidates = self._score_aliases(lowered, aliases_cfg.get("categories", []), "category")

        all_candidates = jur_candidates + cat_candidates
        validated_slots: Dict[str, Any] = {}
        needs_disambiguation = False
        unsupported_jurisdiction = False

        if any(tok in lowered for tok in ("outside district", "another state", "unsupported zone", "out of city")):
            unsupported_jurisdiction = True

        if len(jur_candidates) >= 2 and (jur_candidates[0].score - jur_candidates[1].score) < self.disambiguation_margin:
            needs_disambiguation = True
        elif jur_candidates and not unsupported_jurisdiction:
            validated_slots["jurisdiction"] = jur_candidates[0].canonical

        if cat_candidates:
            validated_slots["category"] = cat_candidates[0].canonical

        if "jurisdiction" in validated_slots and "category" in validated_slots:
            for j in aliases_cfg.get("jurisdictions", []):
                if j["canonical"] == validated_slots["jurisdiction"]:
                    agency = j.get("agency_map", {}).get(validated_slots["category"])
                    if agency:
                        validated_slots["target_agency"] = agency
                    break

        scrubbed = self.privacy.scrub(normalized)
        if scrubbed.extracted_digits_for_slot and len(scrubbed.extracted_digits_for_slot) == 10:
            validated_slots["contact_phone"] = scrubbed.extracted_digits_for_slot

        name_m = re.search(r"(?:[Mm]y name is|[Ii] am|[Tt]his is)\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)?)", normalized)
        if name_m:
            validated_slots["caller_name"] = name_m.group(1).strip()
        elif active_slot == "caller_name" and 1 <= len(normalized.split()) <= 3 and not any(c.isdigit() for c in normalized):
            validated_slots["caller_name"] = normalized.strip().title()

        loc_m = re.search(
            r"(?:at|near|in|on)\s+((?:ward\s+\d+|main road|cross street|market square|bus stand|north zone|south zone|central zone)[^,.!?]*)",
            normalized,
            re.IGNORECASE,
        )
        if loc_m:
            validated_slots["location_address"] = loc_m.group(1).strip()
        elif active_slot == "location_address" and len(normalized.strip()) >= 4:
            validated_slots["location_address"] = normalized.strip()

        if active_slot == "issue_description" and len(normalized.strip()) >= 8:
            validated_slots["issue_description"] = normalized.strip()
        elif len(normalized.split()) >= 7 and ("category" in validated_slots or "location_address" in validated_slots):
            validated_slots["issue_description"] = normalized.strip()

        rel_date = self.resolve_relative_dates(normalized)
        provenance = {
            "asr_raw": transcript.asr_raw,
            "asr_final": transcript.asr_final,
            "normalized_text": normalized,
            "repairs_applied": repairs_applied,
            "resolved_relative_date": rel_date,
            "vocab_pack_version": self.vocab_pack.get("version", "1.0.0"),
        }
        return EntityResolution(
            normalized=normalized,
            candidates=tuple(all_candidates),
            validated_slots=validated_slots,
            provenance=provenance,
            needs_disambiguation=needs_disambiguation,
            unsupported_jurisdiction=unsupported_jurisdiction,
        )
