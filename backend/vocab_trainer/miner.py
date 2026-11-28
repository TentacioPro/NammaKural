"""Local Vocabulary Miner & Hard Denylist Safety Filter (Section 6, Steps 1-2)."""

from __future__ import annotations

import csv
import io
import json
from dataclasses import dataclass, field
from typing import Any, Dict, List, Set


@dataclass
class MinedCandidates:
    keyterms_by_slot: Dict[str, List[str]] = field(default_factory=dict)
    phonetic_repairs: List[Dict[str, Any]] = field(default_factory=list)
    entity_aliases: List[Dict[str, Any]] = field(default_factory=list)
    tts_pronunciations: Dict[str, str] = field(default_factory=dict)
    blocked_by_denylist: List[Dict[str, Any]] = field(default_factory=list)


class VocabularyMiner:
    def __init__(self, hard_denylist: List[str]) -> None:
        self.hard_denylist: Set[str] = {w.strip().lower() for w in hard_denylist}

    def _is_denied(self, phrase: str) -> bool:
        tokens = [t.strip().lower() for t in phrase.split() if t.strip()]
        if not tokens:
            return True
        if phrase.strip().lower() in self.hard_denylist:
            return True
        # Block any repair touching single-token negations/consent words or pure numbers
        if len(tokens) == 1 and (tokens[0] in self.hard_denylist or tokens[0].isdigit()):
            return True
        return any(t in self.hard_denylist for t in tokens)

    def mine_from_oov_diffs(self, oov_diffs: List[Dict[str, Any]]) -> MinedCandidates:
        res = MinedCandidates()
        for item in oov_diffs:
            slot = str(item.get("slot", "location_address"))
            wrong = str(item.get("asr_extracted", "")).strip()
            right = str(item.get("user_corrected", "")).strip()
            if not wrong or not right or wrong.lower() == right.lower():
                continue
            if self._is_denied(wrong) or self._is_denied(right):
                res.blocked_by_denylist.append({"wrong": wrong, "right": right, "reason": "hard_denylist_violation"})
                continue
            res.keyterms_by_slot.setdefault(slot, []).append(right)
            res.phonetic_repairs.append(
                {"wrong": wrong, "right": right, "slot_scope": slot, "confidence_floor": 0.65}
            )
        return res

    def mine_from_dataset(self, content: str, fmt: str = "jsonl") -> MinedCandidates:
        """Ingests JSONL, CSV, or plain TXT term lists."""
        res = MinedCandidates()
        fmt = fmt.lower().strip(".")

        if fmt == "jsonl":
            for line in content.splitlines():
                line = line.strip()
                if not line:
                    continue
                row = json.loads(line)
                self._ingest_row(row, res)
        elif fmt == "csv":
            reader = csv.DictReader(io.StringIO(content))
            for row in reader:
                self._ingest_row(row, res)
        else:
            for line in content.splitlines():
                term = line.strip()
                if term and not self._is_denied(term):
                    res.keyterms_by_slot.setdefault("location_address", []).append(term)
        return res

    def _ingest_row(self, row: Dict[str, Any], res: MinedCandidates) -> None:
        slot = str(row.get("slot") or row.get("slot_scope") or "location_address").strip()
        term = str(row.get("term") or row.get("right") or "").strip()
        wrong = str(row.get("wrong") or row.get("asr_raw") or "").strip()
        pron = str(row.get("pronunciation") or "").strip()

        if wrong and term:
            if self._is_denied(wrong) or self._is_denied(term):
                res.blocked_by_denylist.append({"wrong": wrong, "right": term, "reason": "hard_denylist_violation"})
                return
            res.phonetic_repairs.append(
                {"wrong": wrong, "right": term, "slot_scope": slot, "confidence_floor": 0.65}
            )
        if term and not self._is_denied(term):
            res.keyterms_by_slot.setdefault(slot, []).append(term)
        if term and pron:
            res.tts_pronunciations[term] = pron
