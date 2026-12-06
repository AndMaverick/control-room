"""ProofGate's deterministic contract evaluator.

The evaluator checks declared facts and hashes supplied evidence. It does not
execute tests or authenticate people; those controls belong to protected CI.
"""

from __future__ import annotations

import fnmatch
import hashlib
import json
from pathlib import Path, PurePosixPath
from typing import Any, Iterable


SCHEMA = "proof-gate/v1"


class ContractError(ValueError):
    """Raised when an input cannot be interpreted as a ProofGate contract."""


def _object_without_duplicates(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise ContractError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def load_json(path: str | Path) -> dict[str, Any]:
    try:
        value = json.loads(
            Path(path).read_text(encoding="utf-8"),
            object_pairs_hook=_object_without_duplicates,
        )
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise ContractError(f"cannot read JSON file {path}: {exc}") from exc
    if not isinstance(value, dict):
        raise ContractError(f"top level of {path} must be a JSON object")
    return value


def _safe_relative(value: Any, label: str, *, glob: bool = False) -> str:
    if not isinstance(value, str) or not value or "\\" in value:
        raise ContractError(f"{label} must be a non-empty POSIX path")
    if value.startswith("/"):
        raise ContractError(f"{label} must be relative")
    parts = value.split("/")
    if any(part in {"", ".", ".."} for part in parts):
        raise ContractError(f"{label} contains an unsafe path segment")
    if not glob and any(char in value for char in "*?[]"):
        raise ContractError(f"{label} must be a concrete file path")
    return value


def _string_list(value: Any, label: str) -> list[str]:
    if not isinstance(value, list) or any(not isinstance(item, str) or not item for item in value):
        raise ContractError(f"{label} must be an array of non-empty strings")
    if len(set(value)) != len(value):
        raise ContractError(f"{label} contains duplicates")
    return value


def _matches(path: str, patterns: list[str]) -> bool:
    return any(fnmatch.fnmatchcase(path, pattern) for pattern in patterns)


def _finding(code: str, message: str, severity: str = "error") -> dict[str, str]:
    return {"code": code, "severity": severity, "message": message}


def _canonical_hash(value: Any) -> str:
    encoded = json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()
    return hashlib.sha256(encoded).hexdigest()


def evaluate(
    contract: dict[str, Any],
    change: dict[str, Any],
    evidence_dir: str | Path,
    *,
    changed_files: Iterable[str] | None = None,
    base_ref: str | None = None,
    head_ref: str | None = None,
) -> dict[str, Any]:
    """Evaluate a change and return a stable, JSON-serializable receipt.

    When changed_files is provided, it overrides any file list in the change
    manifest. The GitHub Action supplies this list directly from git diff.
    """
    findings: list[dict[str, str]] = []
    evidence_records: dict[str, dict[str, str]] = {}

    if contract.get("schema") != SCHEMA:
        raise ContractError(f"contract schema must be {SCHEMA}")
    if change.get("schema") != SCHEMA:
        raise ContractError(f"change schema must be {SCHEMA}")
    change_id = contract.get("change_id")
    if not isinstance(change_id, str) or not change_id:
        raise ContractError("contract change_id must be a non-empty string")
    if change.get("change_id") != change_id:
        findings.append(_finding("PG101", "change_id does not match the contract"))

    scope = contract.get("scope")
    if not isinstance(scope, dict):
        raise ContractError("contract scope must be an object")
    allow = [_safe_relative(x, "scope.allow entry", glob=True) for x in _string_list(scope.get("allow"), "scope.allow")]
    deny = [_safe_relative(x, "scope.deny entry", glob=True) for x in _string_list(scope.get("deny", []), "scope.deny")]

    file_source = list(changed_files) if changed_files is not None else change.get("files")
    raw_files = _string_list(file_source, "changed files")
    files = sorted(_safe_relative(path, "changed file") for path in raw_files)
    if not files:
        findings.append(_finding("PG102", "change.files is empty"))

    for path in files:
        if _matches(path, deny):
            findings.append(_finding("PG202", f"denied path: {path}"))
        elif not _matches(path, allow):
            findings.append(_finding("PG201", f"path is outside allowed scope: {path}"))

    risk = change.get("risk", 0)
    threshold = contract.get("approval_risk_threshold", 0)
    if isinstance(risk, bool) or not isinstance(risk, int) or risk < 0:
        raise ContractError("change.risk must be a non-negative integer")
    if isinstance(threshold, bool) or not isinstance(threshold, int) or threshold < 0:
        raise ContractError("approval_risk_threshold must be a non-negative integer")

    required_approvals = _string_list(contract.get("required_approvals", []), "required_approvals")
    approvals = _string_list(change.get("approvals", []), "change.approvals")
    if risk >= threshold:
        missing = sorted(set(required_approvals) - set(approvals))
        if missing:
            findings.append(_finding("PG401", "missing approval(s): " + ", ".join(missing)))

    required_checks = _string_list(contract.get("required_checks"), "required_checks")
    checks = change.get("checks")
    if not isinstance(checks, dict):
        raise ContractError("change.checks must be an object")
    root = Path(evidence_dir).resolve()

    for name in required_checks:
        item = checks.get(name)
        if not isinstance(item, dict):
            findings.append(_finding("PG301", f"required check is missing: {name}"))
            continue
        status = item.get("status")
        if status != "passed":
            findings.append(_finding("PG302", f"required check did not pass: {name}"))
        try:
            rel = _safe_relative(item.get("evidence"), f"checks.{name}.evidence")
            evidence_path = (root / PurePosixPath(rel)).resolve()
            if not evidence_path.is_relative_to(root):
                raise ContractError(f"checks.{name}.evidence escapes the evidence directory")
            content = evidence_path.read_bytes()
            digest = hashlib.sha256(content).hexdigest()
            evidence_records[name] = {"path": rel, "sha256": digest, "status": str(status)}
        except (ContractError, OSError) as exc:
            findings.append(_finding("PG501", f"{name}: {exc}"))

    decision = "PASS" if not findings else "HOLD"
    receipt: dict[str, Any] = {
        "schema": SCHEMA,
        "decision": decision,
        "change_id": change_id,
        "base": base_ref if base_ref is not None else change.get("base"),
        "head": head_ref if head_ref is not None else change.get("head"),
        "risk": risk,
        "files": files,
        "evidence": evidence_records,
        "findings": findings,
        "contract_sha256": _canonical_hash(contract),
    }
    receipt["fingerprint"] = _canonical_hash(receipt)
    return receipt