# Protocol Upgrade Safety Gate

Standalone GenLayer Intelligent Contract primitive for adjudicating whether an
immutable protocol upgrade preserves the integrations declared by its creator.
There is no frontend and no payable surface.

## Verdicts

- `SAFE`
- `BREAKING_CHANGE`
- `SAFE_WITH_MIGRATIONS`
- `REQUIRES_ENGINEERING_REVIEW`

## Why GenLayer

ABI diffs cannot decide whether an integration remains operational. Validators
independently inspect the meaning of the locked old/new interface artifacts and,
when supplied, the migration plan and integration manifest. Consensus reconciles
the semantic verdict, direction, break categories, migration categories, bounded
breaking diagnostic count, affected integration count, and supporting evidence.
It does not accept JSON shape alone.

## Lifecycle

`BUNDLE_LOCKED -> FINALIZED` or `ENGINEERING_REVIEW_REQUIRED`.

Only the assigned reviewer evaluates a bundle. The creator may replace immutable
artifacts once after a review-required result; a second ambiguous result finalizes.

## Input bundle

`create_upgrade` accepts a reviewer, upgrade name, review scope, an integration-key
list, and 2-4 immutable artifacts. The bundle must contain exactly one
`OLD_INTERFACE` and one `NEW_INTERFACE`; it may also contain `MIGRATION_PLAN` and
`INTEGRATION_MANIFEST`. Each artifact has an IPFS/Arweave ID plus redundant primary
and fallback HTTPS gateways.

## Supporting-data invariants

Artifact metadata is persisted only when it matches the locked canonical artifact
key order. The stored breaking and affected integration counts are derived from
bounded diagnostics and material migration requirements. Source availability and
truncation use their own counters, never fabricated impact records.

## Tests

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\gltest.exe tests\ -p no:cacheprovider
```

Deployment is performed by the contract owner; the recorded Studionet evidence is below.

## Deployment evidence

Network: `studionet`

Contract: `0x47B351340Fa0B035536a300B9669CAd6A4B1a5a2`

Explorer: https://explorer-studio.genlayer.com/address/0x47B351340Fa0B035536a300B9669CAd6A4B1a5a2

### Live worked example

On 2026-08-08, the contract accepted an old/new interface bundle whose two IPFS
documents were unavailable from both redundant gateways. `evaluate(0)` reached
accepted consensus with GenVM success and safely returned
`REQUIRES_ENGINEERING_REVIEW`.

- Create: https://explorer-studio.genlayer.com/tx/0x8a1ae55bf03d92d24fa5f3cba9007d32107a2f2489c507cf0e0c130f25eb234f
- Evaluate: https://explorer-studio.genlayer.com/tx/0x5f26be9165775d0d6597d002b506f1984297d6a37073050a40ab90917f98aefe

The accepted output has `unavailable_count: 2`, `affected_integration_count: 0`,
`breaking_diagnostic_count: 0`, no diagnostics, and no migrations. That proves the
contract does not invent integration impact records when source documents are missing.
