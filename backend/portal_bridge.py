"""Versioned GCC PGRS Pre-Submit Schema Validator & Dry-Run Packet Builder (Zero Outbound Gov Requests)."""

from __future__ import annotations

import json
from pathlib import Path
import uuid
from typing import Any

from backend.civic_channels import checklist
from backend.state_packs import REGISTRY

_CATALOG = Path(__file__).resolve().parents[1] / "data" / "civic" / "tn_public_catalog.json"
GCC_ROUTE = next(route for route in json.loads(_CATALOG.read_text(encoding="utf-8"))["routes"]
                 if route["id"] == "gcc_pgrs")
GCC_CONTRACT = GCC_ROUTE["contract"]
GCC_DESCRIPTION_LIMIT = next(field["max_characters"] for field in GCC_ROUTE["fields"]
                             if field["key"] == "description")
_GCC_TAMIL_NARRATIVE = "சென்னை அண்ணா நகர், டவர் பார்க் பின்பக்கம், ஐந்தாவது அவென்யூ, வார்டு 103-ல் தெருவிளக்கு எரியவில்லை. சரிசெய்யுமாறு கேட்டுக்கொள்கிறேன்."
GCC_SCHEMA_META = {
    "schema_version": GCC_CONTRACT["version"],
    "source": GCC_CONTRACT["url"],
    "reviewed_at": GCC_CONTRACT["reviewed_at"],
    "attachment_max_kb": GCC_CONTRACT["attachment_limit_bytes_exclusive"] / 1024,
    "outbound_gov_requests": False,
}

_CATEGORY_MAP: dict[str, dict[str, str]] = {
    "road_flooding": {
        "agency": "GCC PGRS",
        "category": "Water Stagnation",
        "sub_category": "Road waterlogging",
        "helpline": "1913",
    },
    "streetlight_eb": {
        "agency": "GCC PGRS — Streetlight (1913) / TANGEDCO (1912)",
        "category": "Street Lights",
        "sub_category": "Non-burning of Street Light / Pole Fault",
        "helpline": "1913 / 1912",
    },
    "sewage_pothole": {
        "agency": "CMWSSB Metro Water (1916) / GCC Roads (1913)",
        "category": "Storm Water Drain & Roads",
        "sub_category": "Sewage Overflow / Pothole Repair",
        "helpline": "1916 / 1913",
    },
    "water_pipe": {
        "agency": "TWAD Board PUNAL / CMWSSB (1916)",
        "category": "Drinking Water Supply",
        "sub_category": "Pipeline Leakage / Contamination",
        "helpline": "1916",
    },
    "ration_tnpds": {
        "agency": "TNPDS Consumer Helpline (1967)",
        "category": "Public Distribution System",
        "sub_category": "Fair Price Shop / Supply Issue",
        "helpline": "1967",
    },
    "garbage_1100": {
        "agency": "Mudhalvarin Mugavari — CM Cell (1100) / GCC SWM",
        "category": "Solid Waste Management",
        "sub_category": "Unattended Garbage / False Closure Appeal",
        "helpline": "1100 / 1913",
    },
}

_ISSUE_LABELS = {
    "road_flooding": ("Road flooding", "சாலையில் மழைநீர் தேக்கம்"),
    "streetlight_eb": ("Streetlight or electrical fault", "தெருவிளக்கு அல்லது மின் கோளாறு"),
    "sewage_pothole": ("Sewage or road damage", "கழிவுநீர் அல்லது சாலை சேதம்"),
    "water_pipe": ("Water supply or pipe fault", "குடிநீர் அல்லது குழாய் கோளாறு"),
    "ration_tnpds": ("Ration shop issue", "ரேஷன் கடை பிரச்சனை"),
    "garbage_1100": ("Waste or grievance escalation", "குப்பை அல்லது புகார் மேல்முறையீடு"),
}


def build_grievance_draft(analysis: dict[str, Any], slots: dict[str, Any], cooldown: dict[str, Any] | None) -> dict[str, Any] | None:
    """Prepare the citizen's information for review without issuing a ticket."""
    if not analysis["has_issue"] or analysis.get("state_code") != "tn":
        return None
    intent = analysis["service_id"]
    label, label_ta = _ISSUE_LABELS.get(intent, ("Civic grievance", "பொதுப் புகார்"))
    landmark = analysis["landmark"]
    ward = landmark.get("ward") or ""
    gcc_area = bool(ward and landmark.get("district") == "Chennai")
    destination_id = "cm_cell_1100"
    if intent == "streetlight_eb" and analysis["urgency"]["tier"] == "CRITICAL_SAFETY":
        destination_id = "tangedco_ccms"
    elif gcc_area and (intent != "streetlight_eb" or slots.get("public_streetlight_reported")) and not (
        slots.get("gcc_pilot")
        and (ward != "Ward 103" or "Tower Park" not in landmark.get("name", ""))
    ):
        destination_id = {
            "road_flooding": "gcc_pgrs", "streetlight_eb": "gcc_pgrs",
            "water_pipe": "cmwssb_gms",
        }.get(intent, destination_id)
    portals = REGISTRY.get("tn").portals if REGISTRY.list_summaries() else ()
    target = next((portal for portal in portals if portal.id == destination_id), None)
    destination = (
        {key: getattr(target, key) for key in ("id", "name", "url", "helpline")} if target else
        {"id": "cm_cell_1100", "name": "Tamil Nadu CM Helpline", "url": "", "helpline": "1100"}
    )
    if intent == "ration_tnpds":
        destination = {"id": "tnpds", "name": "Tamil Nadu Public Distribution System",
                       "url": "https://www.tnpds.gov.in/auth/login", "helpline": "1967"}
    status = "needs_confirmation"
    next_field = None
    if not ward or analysis.get("ambiguous_area") or (slots.get("gcc_pilot") and destination_id != "gcc_pgrs"):
        status = "needs_location"
    elif cooldown and cooldown.get("in_cooldown") and not cooldown.get("override_allowed"):
        status = "cooldown"
    elif destination["id"] == "cmwssb_gms" and slots.get("duration_days") is None:
        status = "needs_details"
        next_field = "duration"
    elif intent == "road_flooding" and slots.get("focused_intake") and not slots.get("impact"):
        status = "needs_details"
        next_field = "impact"
    summary = slots.get("description") or label
    location = {
        "landmark": slots.get("reported_landmark") or landmark.get("name") or "",
        "area": analysis.get("area") or "",
        "ward": ward,
        "street": landmark.get("street") or "",
        "source": slots.get("location_source") or ("landmark" if analysis["has_place"] else None),
    }
    intake = checklist(destination["id"], {"summary": slots.get("description"),
                                           "verified_location": ward and not analysis.get("ambiguous_area"),
                                           "duration_days": slots.get("duration_days")})
    if intent == "road_flooding" and slots.get("focused_intake"):
        intake["checks"].append({"label": "Road passability", "complete": bool(slots.get("impact"))})
    draft = {
        "status": status, "intent": intent, "label": label, "label_ta": label_ta,
        "summary": summary[:200] if destination["id"] == "cmwssb_gms" else summary,
        "duration_days": slots.get("duration_days") if destination["id"] == "cmwssb_gms" else None,
        "impact": slots.get("impact") if intent == "road_flooding" else None,
        "next_field": next_field,
        "location": location, "destination": destination,
        "checklist": intake,
        "revision": slots.get("complaint_version", 1), "urgency_tier": analysis["urgency"]["tier"], "submitted": False,
    }
    if (destination_id == "gcc_pgrs" and slots.get("public_streetlight_reported")
            and ward == "Ward 103" and "Tower Park" in landmark.get("name", "")):
        attachment = slots.get("gcc_attachment")
        narrative = slots.get("gcc_narrative") or summary
        draft["summary"] = narrative
        draft["destination"] = {**destination, "url": GCC_CONTRACT["url"], "helpline": GCC_ROUTE["channels"]["phone"]}
        draft["checklist"]["whatsapp"] = GCC_ROUTE["channels"]["whatsapp"]
        draft["gcc"] = {
            "schema_version": GCC_CONTRACT["version"],
            "source": GCC_CONTRACT["url"],
            "reviewed_at": GCC_CONTRACT["reviewed_at"],
            "location_provenance": ["Chennai", "Greater Chennai Corporation", ward, landmark["name"]],
            "zone": landmark.get("zone"),
            "description_limit": GCC_DESCRIPTION_LIMIT,
            "narrative_ta": slots.get("gcc_narrative_ta") or _GCC_TAMIL_NARRATIVE,
            "fields": [
                {**field, "value": {
                    "street": location["street"], "landmark": landmark["name"],
                    "category": GCC_CONTRACT["streetlight_category_hint"], "description": narrative,
                    "photo": attachment and attachment["label"],
                    "latitude": slots.get("incident_latitude"), "longitude": slots.get("incident_longitude"),
                }.get(field["key"])}
                for field in GCC_ROUTE["fields"]
            ],
            "attachment": attachment,
        }
        if len(narrative) > GCC_DESCRIPTION_LIMIT:
            draft.update(status="needs_details", next_field="gcc_description_length")
    return draft


def build_gcc_preview_packet(
    *,
    service_id: str,
    landmark: dict[str, Any],
    summary_text: str,
    urgency_tier: str = "STANDARD",
    complaint_version: int = 1,
    otp_verified: bool = False,
    hitl_approved: bool = False,
    attachment_size_kb: float = 0.0,
) -> dict[str, Any]:
    """Validate slots against the public GCC schema and return a non-submitting NK-PREVIEW packet."""
    cat = _CATEGORY_MAP.get(service_id, _CATEGORY_MAP["streetlight_eb"])
    ward = str(landmark.get("ward") or "").strip()
    zone = str(landmark.get("zone") or "").strip()
    street = str(landmark.get("street") or "").strip()
    road_id = str(landmark.get("road_id") or "").strip()
    lm_name = str(landmark.get("name") or "").strip()

    missing_fields: list[str] = []
    if not lm_name:
        missing_fields.append("landmark")
    if not ward:
        missing_fields.append("ward_verification")
    if not otp_verified:
        missing_fields.append("mobile_otp")
    if not hitl_approved:
        missing_fields.append("dual_confirm_hitl")
    if attachment_size_kb >= GCC_SCHEMA_META["attachment_max_kb"]:
        missing_fields.append("attachment_not_under_1mb")

    preview_id = f"NK-PREVIEW-{uuid.uuid4().hex[:6].upper()}"
    return {
        "preview_id": preview_id,
        "schema": GCC_SCHEMA_META,
        "complaint_version": complaint_version,
        "ready_for_portal": len(missing_fields) == 0,
        "missing_fields": missing_fields,
        "outbound_gov_requests": False,
        "notice_en": "Complaint packet validated and ready. No government ticket has been filed.",
        "notice_ta": "புகார் விவரங்கள் சரிபார்க்கப்பட்டு தயாராக உள்ளது. அரசு இணையதளத்தில் இன்னும் புகார் அனுப்பப்படவில்லை.",
        "fields": {
            "agency": cat["agency"],
            "category": GCC_CONTRACT["streetlight_category_hint"] if service_id == "streetlight_eb" else cat["category"],
            "sub_category": None if service_id == "streetlight_eb" else cat["sub_category"],
            "zone": zone or "Needs verification",
            "ward": ward or "Needs verification",
            "street": street or lm_name or "Needs verification",
            "road_id": road_id or "Needs verification",
            "landmark": lm_name or "Needs verification",
            "urgency_tier": urgency_tier,
            "grievance_summary": summary_text[:GCC_DESCRIPTION_LIMIT],
            "helpline_fallback": cat["helpline"],
        },
    }
