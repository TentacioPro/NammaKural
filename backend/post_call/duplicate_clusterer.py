"""Advisory Spatial/Temporal Duplicate Clusterer (NEVER auto-drops urgent hazards)."""

from __future__ import annotations

import hashlib
import time
from typing import List, Optional

from backend.core.contracts import CaseRecord


class AdvisoryDuplicateClusterer:
    def __init__(self, window_hours: float = 24.0) -> None:
        self.window_sec = window_hours * 3600.0

    def assign_cluster(self, target: CaseRecord, existing_cases: List[CaseRecord]) -> Optional[str]:
        """Groups cases sharing jurisdiction + category + normalized location token within time window.

        Strictly advisory for staff visibility — never suppresses or auto-drops any case.
        """
        jur = str(target.slots.get("jurisdiction", "")).strip().lower()
        cat = str(target.slots.get("category", "")).strip().lower()
        loc = str(target.slots.get("location_address", "")).strip().lower()
        if not jur or not cat or not loc:
            return None

        loc_tokens = set(loc.split())
        now = target.created_at_utc or time.time()

        for other in existing_cases:
            if other.case_id == target.case_id:
                continue
            if abs(now - other.created_at_utc) > self.window_sec:
                continue
            o_jur = str(other.slots.get("jurisdiction", "")).strip().lower()
            o_cat = str(other.slots.get("category", "")).strip().lower()
            o_loc = set(str(other.slots.get("location_address", "")).strip().lower().split())
            if jur == o_jur and cat == o_cat and len(loc_tokens & o_loc) >= 1:
                if other.cluster_id:
                    return other.cluster_id
                sig = hashlib.sha256(f"{jur}:{cat}:{sorted(loc_tokens & o_loc)[0]}".encode()).hexdigest()[:8].upper()
                return f"CLU-{sig}"
        return None
