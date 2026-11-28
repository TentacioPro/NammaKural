"""CPU-Safe Local Vocabulary Artifact Compiler (Prefix Trie, Phonetic Map, Alias Index, Pronunciation Pack)."""

from __future__ import annotations

import copy
from typing import Any, Dict, List

from backend.vocab_trainer.miner import MinedCandidates


class PrefixTrie:
    """In-memory symbolic prefix trie for streaming shallow-fusion / contextual biasing."""

    def __init__(self) -> None:
        self.root: Dict[str, Any] = {}

    def insert(self, phrase: str) -> None:
        node = self.root
        for token in phrase.lower().split():
            node = node.setdefault(token, {})
        node["__END__"] = phrase

    def match_prefix(self, prefix: str) -> List[str]:
        node = self.root
        for token in prefix.lower().split():
            if token not in node:
                return []
            node = node[token]
        results: List[str] = []
        self._collect(node, results)
        return results

    def _collect(self, node: Dict[str, Any], out: List[str]) -> None:
        if "__END__" in node:
            out.append(node["__END__"])
        for k, v in node.items():
            if k != "__END__" and isinstance(v, dict):
                self._collect(v, out)


class VocabularyCompiler:
    def compile_candidate_pack(
        self,
        base_pack: Dict[str, Any],
        mined: MinedCandidates,
        max_keyterms_per_slot: int = 40,
    ) -> Dict[str, Any]:
        candidate = copy.deepcopy(base_pack)

        # Bump patch version
        ver = str(candidate.get("version", "1.0.0")).split(".")
        try:
            ver[-1] = str(int(ver[-1]) + 1)
        except ValueError:
            ver = ["1", "0", "1"]
        candidate["version"] = ".".join(ver)

        # Layer 1: State-scoped ASR keyterms (size-capped)
        kt = candidate.setdefault("asr_keyterms", {})
        for slot, terms in mined.keyterms_by_slot.items():
            merged = list(dict.fromkeys(kt.get(slot, []) + terms))[:max_keyterms_per_slot]
            kt[slot] = merged

        # Layer 2: Phonetic repairs
        existing_pairs = {(r["wrong"].lower(), r["right"].lower()) for r in candidate.get("phonetic_repairs", [])}
        for rep in mined.phonetic_repairs:
            key = (rep["wrong"].lower(), rep["right"].lower())
            if key not in existing_pairs:
                candidate.setdefault("phonetic_repairs", []).append(rep)
                existing_pairs.add(key)

        # Layer 4: TTS pronunciation overrides
        prons = candidate.setdefault("tts_pronunciations", {})
        prons.update(mined.tts_pronunciations)

        return candidate

    def build_prefix_trie(self, pack: Dict[str, Any]) -> PrefixTrie:
        trie = PrefixTrie()
        for terms in pack.get("asr_keyterms", {}).values():
            for t in terms:
                trie.insert(t)
        return trie
