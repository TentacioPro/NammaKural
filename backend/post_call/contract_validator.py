"""Versioned Channel Contract & Attachment MIME/Size Validator."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any, Dict, List

from backend.core.contracts import CaseRecord


@dataclass
class ValidationReport:
    valid: bool
    errors: List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)


class ContractValidator:
    def __init__(self, channel_cfg: Dict[str, Any]) -> None:
        self.channel_cfg = channel_cfg

    def validate(self, case: CaseRecord) -> ValidationReport:
        errors: List[str] = []
        warnings: List[str] = []

        for req in self.channel_cfg.get("required_fields", []):
            val = case.slots.get(req)
            if val is None or str(val).strip() == "":
                errors.append(f"missing_required_field:{req}")

        constraints = self.channel_cfg.get("field_constraints", {})
        for field_name, rules in constraints.items():
            val = str(case.slots.get(field_name, ""))
            if not val:
                continue
            if "min_length" in rules and len(val) < int(rules["min_length"]):
                errors.append(f"field_too_short:{field_name}")
            if "max_length" in rules and len(val) > int(rules["max_length"]):
                errors.append(f"field_too_long:{field_name}")
            if "pattern" in rules and not re.match(rules["pattern"], val):
                errors.append(f"field_pattern_mismatch:{field_name}")

        att_cfg = self.channel_cfg.get("attachments", {})
        max_count = int(att_cfg.get("max_count", 3))
        max_size = int(att_cfg.get("max_size_bytes", 5_242_880))
        allowed_mimes = set(att_cfg.get("allowed_mime_types", ["image/jpeg", "image/png", "application/pdf"]))

        if len(case.attachments) > max_count:
            errors.append(f"too_many_attachments:{len(case.attachments)}>{max_count}")

        for att in case.attachments:
            if not att.consent_verified:
                errors.append(f"attachment_missing_consent:{att.attachment_id}")
            if att.mime_type not in allowed_mimes:
                errors.append(f"attachment_disallowed_mime:{att.mime_type}")
            if att.size_bytes > max_size:
                errors.append(f"attachment_too_large:{att.size_bytes}>{max_size}")

        if self.channel_cfg.get("server_side_rate_limit") == "unknown":
            warnings.append("server_side_rate_limit_unknown_by_contract")

        return ValidationReport(valid=(len(errors) == 0), errors=errors, warnings=warnings)
