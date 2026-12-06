"""Command line interface for ProofGate."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Sequence

from .core import ContractError, evaluate, load_json


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="proof-gate", description="Check an agent change against a deterministic contract.")
    sub = parser.add_subparsers(dest="command", required=True)
    run = sub.add_parser("evaluate", help="evaluate scope, required evidence, and approvals")
    run.add_argument("--contract", required=True, type=Path)
    run.add_argument("--change", required=True, type=Path)
    run.add_argument("--evidence-dir", required=True, type=Path)
    run.add_argument("--format", choices=("text", "json"), default="text")
    run.add_argument("--output", type=Path, help="write the complete receipt to this path")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    try:
        receipt = evaluate(
            load_json(args.contract),
            load_json(args.change),
            args.evidence_dir,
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