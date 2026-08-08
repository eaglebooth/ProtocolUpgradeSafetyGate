# Protocol Upgrade Safety Gate Release Evidence

Network: `studionet`

Contract: `0x47B351340Fa0B035536a300B9669CAd6A4B1a5a2`

Explorer: https://explorer-studio.genlayer.com/address/0x47B351340Fa0B035536a300B9669CAd6A4B1a5a2

| Gate | Status | Evidence |
|---|---|---|
| Contract schema | PASS | ASCII/AST verified locally; Direct Mode deployed the contract |
| Local tests | PASS | 8 tests pass, including semantic verdicts and unavailable-source invariants |
| Runtime writes | PASS | [create_upgrade](https://explorer-studio.genlayer.com/tx/0x8a1ae55bf03d92d24fa5f3cba9007d32107a2f2489c507cf0e0c130f25eb234f) and [evaluate](https://explorer-studio.genlayer.com/tx/0x5f26be9165775d0d6597d002b506f1984297d6a37073050a40ab90917f98aefe) sent on Studionet |
| Consensus | PASS | `evaluate(0)` is accepted and GenVM reports `SUCCESS` |
| State safety | PASS | Accepted output has two unavailable sources with zero affected integrations, zero breaking diagnostics, zero stored diagnostics, and zero migrations |
| Value custody | PASS | No payable or transfer surface |

The worked example intentionally exercises the safe unavailable-source branch. It is
not a claim that a real protocol upgrade is safe or unsafe.
