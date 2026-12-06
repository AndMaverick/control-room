# ProofGate

**A deterministic merge gate for work produced by agents.**

The coding agent says the task is done. ProofGate checks the change against the scope and evidence contract the team set before the work began, then emits a portable receipt reviewers can inspect offline.

One command. No model call in the decision path. No telemetry.

## Quickstart

Requires Python 3.10+.

```sh
cd proof-gate
python -m pip install -e .
proof-gate evaluate \
  --contract examples/contract.json \
  --change examples/change.json \
  --evidence-dir examples/evidence
```

The sample prints **PASS** and a receipt fingerprint. Try changing `src/refunds/policy.py` to `src/auth/policy.py` in `examples/change.json`: the gate returns **HOLD** because the file is outside the approved scope.

## What the gate checks

- Every changed path is inside an allowed glob and outside every denied glob.
- Every required check is declared as passed and points to a readable evidence file inside the evidence directory.
- Evidence files are hashed into the receipt. Changing one changes the fingerprint.
- Risk at or above the contract threshold has every named approval.
- The contract and change refer to the same change ID.
- The output is deterministic: identical inputs produce the same receipt fingerprint.

`proof-gate evaluate` exits 0 for PASS and 1 for HOLD. Use `--format json` to pass the receipt to a pull-request bot or archive it with the release record.

## Put it in a workflow

Run the gate as a required job after the named CI jobs. Keep branch protection responsible for enforcing required jobs and reviewer identity; ProofGate makes the declared scope and evidence legible in one receipt.

```yaml
- name: Evaluate agent change contract
  run: >-
    proof-gate evaluate
    --contract .proof-gate/contract.json
    --change .proof-gate/change.json
    --evidence-dir artifacts/evidence
    --format json
```

The contract, change manifest, and evidence artifacts should be produced or reviewed by trusted workflow steps. A manifest supplied only by the agent is an assertion, not independent proof.

## What the receipt proves

It proves that the supplied paths satisfy the supplied contract, that required evidence files existed with the recorded bytes, and that declared approvals met the configured names. It does **not** prove that a test really ran, that an approval identity is authentic, or that the change is correct. Use protected CI jobs and GitHub's required-review rules for those facts.

The receipt is an integrity fingerprint, not a digital signature. It has no signing key and makes no claim about who created its inputs.

## Contract

See `examples/contract.json`. Its versioned JSON format defines the change ID, allowed and denied path globs, required checks, approvals, and the risk threshold that triggers them.

## Why this exists

Code maps help agents understand a repository. Specs help them plan a change. Runtimes help teams run more agents. The final merge still asks whether the code changed only what the team authorized, and whether the evidence for accepting it is there.

ProofGate gives that review a small, deterministic surface: **scope, evidence, decision, receipt**.

Built by [AndMaverick](https://www.andmaverick.com), as part of the [Control Room](https://github.com/AndMaverick/control-room).