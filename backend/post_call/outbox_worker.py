"""Transactional Outbox Consumer & Idempotent Post-Call Dispatcher.

Implements Section 4 (Honest Case Lifecycle State Machine):
DRAFT -> APPROVED -> DISPATCHING -> CHANNEL_OPENED (submitted=false) | REPORTED_BY_USER | VERIFIED
Never fabricates official agency submission when manual portal OTP/CAPTCHA is required.
"""

from __future__ import annotations

import uuid
from typing import Any, Dict, List

import httpx

from backend.adapters.llm import generate_formal_petition
from backend.adapters.store import SQLiteCaseStore
from backend.core.contracts import AuditLog, CaseStatus
from backend.post_call.contract_validator import ContractValidator
from backend.post_call.duplicate_clusterer import AdvisoryDuplicateClusterer


class PostCallOutboxWorker:
    def __init__(self, store: SQLiteCaseStore, channel_cfg: Dict[str, Any]) -> None:
        self.store = store
        self.channel_cfg = channel_cfg
        self.validator = ContractValidator(channel_cfg)
        self.clusterer = AdvisoryDuplicateClusterer()

    def process_once(self, batch_size: int = 10) -> List[Dict[str, Any]]:
        """Polls pending outbox events and executes idempotent post-call dispatch."""
        events = self.store.fetch_pending_outbox(limit=batch_size)
        results: List[Dict[str, Any]] = []
        existing_cases = self.store.list_cases(limit=200)

        for ev in events:
            ev.attempts += 1
            ev.status = "PROCESSING"
            self.store.update_outbox(ev)

            case = self.store.get_case(ev.case_id)
            if not case:
                ev.status = "DLQ"
                ev.last_error = "case_not_found"
                self.store.update_outbox(ev)
                continue

            # 1. Validate against versioned channel contract
            report = self.validator.validate(case)
            if not report.valid:
                ev.status = "DLQ"
                ev.last_error = ";".join(report.errors)
                self.store.update_outbox(ev)
                results.append({"case_id": case.case_id, "status": "DLQ", "errors": report.errors})
                continue

            # 2. Advisory duplicate clustering
            cluster_id = self.clusterer.assign_cluster(case, existing_cases)
            if cluster_id:
                case.cluster_id = cluster_id

            # 3. Ensure formal petition is populated
            if not case.formal_petition:
                case.formal_petition = generate_formal_petition(case.slots, case.case_id, case.draft_revision)

            case.status = CaseStatus.DISPATCHING
            self.store.save_case_and_outbox(case)

            # 4. Idempotent channel dispatch
            mode = self.channel_cfg.get("delivery_mode", "handoff_package")
            webhook_url = self.channel_cfg.get("webhook_url", "")

            if mode == "authorized_api" and webhook_url:
                try:
                    resp = httpx.post(
                        webhook_url,
                        json={
                            "idempotency_key": ev.idempotency_key,
                            "case_id": case.case_id,
                            "draft_revision": case.draft_revision,
                            "slots": case.slots,
                            "formal_petition": case.formal_petition,
                        },
                        timeout=5.0,
                    )
                    resp.raise_for_status()
                    body = resp.json()
                    case.external_ref = body.get("receipt_id")
                    case.external_ref_verified = bool(case.external_ref)
                    case.status = CaseStatus.VERIFIED if case.external_ref_verified else CaseStatus.CHANNEL_OPENED
                except Exception as exc:
                    ev.status = "DLQ" if ev.attempts >= 3 else "PENDING"
                    ev.last_error = str(exc)
                    self.store.update_outbox(ev)
                    results.append({"case_id": case.case_id, "status": ev.status, "error": str(exc)})
                    continue
            else:
                # Honest User Handoff Package (submitted=False)
                case.status = CaseStatus.CHANNEL_OPENED
                case.handoff_package = {
                    "submitted": False,
                    "portal_url": self.channel_cfg.get("portal_url", ""),
                    "captcha_required": bool(self.channel_cfg.get("captcha_required", True)),
                    "idempotency_key": ev.idempotency_key,
                    "copy_ready_fields": dict(case.slots),
                    "formal_petition": case.formal_petition,
                    "advisory_cluster_id": case.cluster_id,
                }

            self.store.save_case_and_outbox(case)
            ev.status = "COMPLETED"
            self.store.update_outbox(ev)

            self.store.append_audit(
                AuditLog(
                    audit_id=f"AUD-{uuid.uuid4().hex[:8]}",
                    session_id=case.session_id,
                    actor_role="post_call_worker",
                    action="POST_CALL_DISPATCHED",
                    details_redacted={
                        "case_id": case.case_id,
                        "status": case.status.value,
                        "cluster_id": case.cluster_id,
                        "idempotency_key": ev.idempotency_key[:12],
                    },
                )
            )
            results.append({"case_id": case.case_id, "status": case.status.value, "cluster_id": case.cluster_id})

        return results
