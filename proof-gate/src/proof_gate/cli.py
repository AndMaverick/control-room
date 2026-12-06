"""Command line interface for ProofGate."""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path
from typing import Sequence

from .core import ContractError, evaluate, load_json


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="proof-gate",
        description="Check an agent change against a deterministic contract.",
    )
    sub = parser.add_subparsers(dest="command", required=True)
    run = sub.add_parser("evaluate", help="evaluate scope, required evidence, and approvals")
    run.add_argument("--contract", required=True, type=Path)
    run.add_argument("--change", required=True, type=Path)
    run.add_argument("--evidence-dir", required=True, type=Path)
    run.add_argument("--base-ref", help="Git base ref; changed paths come from git diff")
    run.add_argument("--head-ref", help="Git head ref; changed paths come from git diff")
    run.add_argument("--format", choices=("text", "json"), default="text")
    run.add_argument("--output", type=Path, help="write the complete receipt to this path")
    return parser


def _git_changed_files(base_ref: str, head_ref: str) -> list[str]:
    for label, ref in (("base", base_ref), ("head", head_ref)):
        if not re.fullmatch(r"[A-Za-z0-9._/-]+", ref) or ref.startswith("-") or ".." in ref:
            raise ContractError(f"{label} ref contains unsupported characters")
    try:
        result = subprocess.run(
            ["git", "diff", "--name-only", "-z", f"{base_ref}...{head_ref}", "--"],
            check=False,
            capture_output=True,
        )
    except OSError as exc:
        raise ContractError(f"could not start git: {exc}") from exc
    if result.returncode:
        detail = result.stderr.decode("utf-8", "replace").strip()
        raise ContractError(f"git diff failed: {detail or result.returncode}")
    try:
        return [path.decode("utf-8") for path in result.stdout.split(b"\0") if path]
    except UnicodeDecodeError as exc:
        raise ContractError("a changed path is not valid UTF-8") from exc


def main(argv: Sequence[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    if bool(args.base_ref) != bool(args.head_ref):
        print("proof-gate: --base-ref and --head-ref must be supplied together", file=sys.stderr)
        return 2
    try:
        contract = load_json(args.contract)
        change = load_json(args.change)
        changed_files = None
        if args.base_ref:
            changed_files = _git_changed_files(args.base_ref, args.head_ref)
        receipt = evaluate(
            contract,
            change,
            args.evidence_dir,
            changed_files=changed_files,
            base_ref=args.base_ref,
            head_ref=args.head_ref,
        )
    except ContractError as exc:
        print(f"proof-gate: {exc}", file=sys.stderr)
        return 2

    rendered = json.dumps(receipt, indent=2, sort_keys=True)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered + "\n", encoding="utf-8")
    if args.format == "json":
        print(rendered)
    else:
        print(f"{receipt['decision']}  {receipt['change_id']}")
        for finding in receipt["findings"]:
            print(f"{finding['severity'].upper()} {finding['code']}  {finding['message']}")
        print(f"receipt  sha256:{receipt['fingerprint']}")
    return 0 if receipt["decision"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())