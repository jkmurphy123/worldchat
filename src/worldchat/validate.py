from __future__ import annotations

from typing import Any


class ValidationError(Exception):
    pass


def soft_validate_patch_envelope(envelope: dict[str, Any]) -> None:
    """
    Lightweight checks. You can replace this with full JSON Schema later.
    """
    if not isinstance(envelope, dict):
        raise ValidationError("Envelope is not a JSON object.")
    for k in ["intent", "task_id", "changes", "preview", "questions"]:
        if k not in envelope:
            raise ValidationError(f"Missing required key: {k}")
    if envelope["intent"] != "draft_changes":
        raise ValidationError("intent must be 'draft_changes'")
    if not isinstance(envelope["changes"], list) or not envelope["changes"]:
        raise ValidationError("changes must be a non-empty array")


def soft_validate_changes_against_samples(
    envelope: dict[str, Any],
    allowed_fields_by_type: dict[str, list[str]],
) -> list[str]:
    """
    Returns warnings (non-fatal): unknown atom_type, extra fields, etc.
    """
    warnings: list[str] = []
    for ch in envelope.get("changes", []):
        atom_type = ch.get("atom_type")
        op = ch.get("op")
        payload = ch.get("payload")
        if atom_type not in allowed_fields_by_type:
            warnings.append(f"Unknown atom_type '{atom_type}' (no sample file).")
            continue
        if not isinstance(payload, dict):
            warnings.append(f"{op} {atom_type}: payload is not an object.")
            continue
        allowed = set(allowed_fields_by_type[atom_type])
        for key in payload.keys():
            if key not in allowed:
                warnings.append(f"{op} {atom_type}: field '{key}' not in sample.")
    return warnings
