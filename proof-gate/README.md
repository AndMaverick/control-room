# ProofGate

**Make every AI-generated pull request earn its merge.**

ProofGate checks whether a proposed change stayed inside its approved scope, whether required evidence is present, and whether risk-based approvals were declared. It returns one deterministic decision with a portable receipt.

[Try the live demo](https://andmaverick.github.io/control-room/proof-gate/demo.html) · [Read the source](https://github.com/AndMaverick/control-room/tree/main/proof-gate)

One command. No model call in the decision path. No telemetry.

## Install

Requires Python 3.10+.

```sh
python -m pip install "git+https://github.com/AndMaverick/control-room.git#subdirectory=proof-gate"
proof-gate evaluate --contract .proof-gate/contract.json --change .proof-gate/change.json --evidence-dir artifacts/evidence
```

For the worked sample:

```sh
git clone https://github.com/AndMaverick/control-room.git
cd control-room/proof-gate
python -m pip install -e .
proof-gate evaluate --contract examples/contract.json --change examples/change.json --evidence-dir examples/evidence
```

The sample prints **PASS** and a receipt fingerprint. Change a path in `examples/change.json` to `src/auth/policy.py`: the gate returns **HOLD** because that path is outside the approved scope.

## Add it to GitHub Actions

ProofGate is a composite GitHub Action. It reads changed paths from Git itself, so the change manifest cannot hide an out-of-scope file.

```yaml
name: ProofGate
on: [pull_request]
jobs:
  proof-gate:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
        with:
          fetch-depth: 0
      - uses: AndMaverick/control-room/proof-gate@main
        with:
          contract: .proof-gate/contract.json
          change: .proof-gate/change.json
          evidence-dir: artifacts/evidence
          base-ref: ${{ github.event.pull_request.base.sha }}
          head-ref: ${{ github.event.pull_request.head.sha }}
```

Run the gate after the required CI jobs, then make this workflow a required check in branch protection. Keep the contract on a protected branch. The contract defines allowed and denied path globs, required checks, and the risk threshold for approvals.

## What it checks

- Every changed path is inside an allowed glob and outside every denied glob.
- Every required check is declared as passed and points to a readable evidence file inside the evidence directory.
- Evidence files are hashed into the receipt. Changing one changes the fingerprint.
- Risk at or above the contract threshold has every named approval.
- The contract and change refer to the same change ID.
- Identical inputs produce the same receipt fingerprint.

When base and head refs are supplied, ProofGate uses `git diff base...head`; it ignores the manifest's file list. `proof-gate evaluate` exits 0 for PASS and 1 for HOLD. Use `--format json` to archive the receipt or send it to a pull-request bot.

## What the receipt proves

It proves that the supplied paths satisfy the supplied contract, required evidence files existed with the recorded bytes, and declared approvals met the configured names. It does **not** prove that a test really ran or that an approval identity is authentic. Use protected CI jobs and GitHub's required-review rules for those facts. Check results and approval names in the manifest must come from trusted workflow steps, not the coding agent.

The receipt is an integrity fingerprint, not a digital signature. It has no signing key and makes no claim about who created its inputs.

## Contract

See `examples/contract.json` and `examples/change.json`. The versioned JSON format defines the change ID, allowed and denied path globs, required checks, approvals, and the risk threshold that triggers them.

Built by [AndMaverick](https://www.andmaverick.com), as part of the [Control Room](https://github.com/AndMaverick/control-room).