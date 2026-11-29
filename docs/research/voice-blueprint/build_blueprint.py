"""Build BLUEPRINT.json and print coverage stats from blueprint_data.py.

Run: python -I docs/research/voice-blueprint/build_blueprint.py
"""
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from blueprint_data import CONCEPTS, EXTRA_CRITERIA, LAYERS  # noqa: E402

REPO = HERE.parents[2]
OLD = json.loads((REPO / "docs/build/CONCEPTS.json").read_text(encoding="utf-8"))["concepts"]
OLD_IDS = [c["id"] for c in OLD]
REFS_FILE = HERE / "references.json"
REFS = json.loads(REFS_FILE.read_text(encoding="utf-8")) if REFS_FILE.exists() else {}

STATUS = {"M": "missing", "S": "stub", "P": "partial", "B": "built, unverified", "V": "verified", "N": "not needed yet"}


def main() -> None:
    ids = [c[0] for c in CONCEPTS]
    dupes = [i for i, n in Counter(ids).items() if n > 1]
    assert not dupes, f"duplicate ids: {dupes}"
    concepts = []
    old_to_new = defaultdict(list)
    for cid, title, criteria, old, status, evidence in CONCEPTS:
        criteria = list(criteria) + EXTRA_CRITERIA.get(cid, [])
        assert status in STATUS, cid
        for o in old:
            assert o in OLD_IDS, f"{cid} maps unknown {o}"
            old_to_new[o].append(cid)
        concepts.append({
            "id": cid, "layer": cid[0], "layer_name": LAYERS[cid[0]], "title": title.split(" (oss-")[0],
            "source": "oss survey" if " (oss-" in title else "blueprint",
            "criteria": criteria, "old_concepts": old, "build5_status": status,
            "build5_status_name": STATUS[status], "build5_evidence": evidence,
            "references": REFS.get(cid, []),
        })
    unmapped = [o for o in OLD_IDS if o not in old_to_new]
    generic = [c for c in concepts if c["layer"] != "Z"]
    stats = {
        "concepts_total": len(concepts),
        "concepts_generic": len(generic),
        "concepts_domain": len(concepts) - len(generic),
        "criteria_total": sum(len(c["criteria"]) for c in concepts),
        "criteria_generic": sum(len(c["criteria"]) for c in generic),
        "new_generic_without_old_equivalent": sum(1 for c in generic if not c["old_concepts"]),
        "status_generic": dict(Counter(c["build5_status"] for c in generic)),
        "status_all": dict(Counter(c["build5_status"] for c in concepts)),
        "per_layer": {
            L: {"name": n, "concepts": sum(1 for c in concepts if c["layer"] == L),
                "status": dict(Counter(c["build5_status"] for c in concepts if c["layer"] == L))}
            for L, n in LAYERS.items()
        },
        "old_concepts_unmapped": unmapped,
    }
    out = {"title": "Full-stack voice agent blueprint", "date": "2026-11-29", "status_codes": STATUS,
           "layers": LAYERS, "stats": stats, "concepts": concepts,
           "old_to_new": dict(old_to_new)}
    (HERE / "BLUEPRINT.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(stats, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
