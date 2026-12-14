# Purpose and core concepts

Source: §§1–3 of the [plan](https://drive.google.com/file/d/1rgsoccJDTiB6CGezuXqQebaQmcyAn9H7/view).

## The experiment

The goal is an auditable experiment in using an LLM and Lean to synthesize and verify components of PoR-weighted Cordial Miners. The LLM proposes artifacts and repairs; Lean, checkers, tests, and human review supply distinct forms of evidence. A proof establishes its formal statement under its stated assumptions, not that the statement perfectly captures the intended protocol or that an unverified runtime is correct.

## Protocol concepts

- **Blocklace:** a finite, parent-closed, acyclic graph of signed blocks. Parent links support observation and evidence about other blocks. A block with missing parents must not simply be inserted into a closed blocklace.
- **Proof of Reputation:** participants have weights fixed in a committee snapshot. Weighted thresholds depend on total snapshot weight, not merely the number of participants. Certificate validity is checked against its original snapshot.
- **Weighted certificates:** a collector checks evidence, deduplicates signers, sums eligible weight, and emits a checkable certificate once the specified threshold is crossed. A fixed join is only appropriate in the special case justified by the threshold and weights.
- **Final leaders and ordering:** evidence for ratification and super-ratification supports final-leader certificates. The deterministic `tauOrd` ordering procedure uses final leaders and blocklace information to produce an ordered prefix.
- **Threshold and conditional finality:** threshold finality relies on certificate overlap and the adversarial-weight and honesty assumptions. Conditional finality additionally relies on a sound relationship between implementation-level health evidence and the semantic health regime. The two forms must remain distinguishable.

## Formal and execution concepts

`CMSpec` describes abstract behavior; `CMRef` is an executable reference; `Trec` and `Tfine` describe coarse and evidence-level operational behavior. The abstraction map connects fine steps to coarse behavior. `CMIR` is the proposed typed rewrite/message-passing representation from which restricted target code is generated. Route agreement asks the routes through the system to agree through the common semantics, with the exact strength of each claim stated.

Semitopology and coalition overlap provide a language for the health assumptions; union closure alone does not establish safety. OSLF and TyLA concern the structural reconstruction of operational rules. TyLAA diagnoses properties including guardedness, internal confluence, visible determinism, symmetric history determinacy, and dependencies. These are proof or checker obligations, not automatic consequences of using the terminology.

## Evidence and limits

The source distinguishes formal proofs, executable checks, simulation results, and trusted assumptions. Cryptographic primitives, fairness and delivery, health-policy soundness, and target runtimes may remain external boundaries. Finite tests provide evidence for tested scenarios; they do not prove an unbounded liveness theorem.
