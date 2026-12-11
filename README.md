# PoR-Weighted Cordial Miners: LLM + Lean Guided Synthesis and Verification

This repository implements an experimental formal-methods and synthesis pipeline for **Proof-of-Reputation (PoR) Weighted Cordial Miners**. 

Rather than hand-writing free-form consensus code or blindly trusting LLM-generated code, this project uses an **LLM harnessed to the Lean 4 proof assistant** to synthesize, verify, and test modular consensus components in a typed rewrite/message-passing intermediate representation (**CMIR**), with target code generation to **MeTTa-IL** and a restricted **RholangCore** subset.

---

## 1. Core Thesis & Method

1. **LLM Proposes, Lean Disposes:** The LLM acts as a code-generation, proof-search, and counterexample-driven repair agent. **Lean 4** acts as the hard mathematical gatekeeper. No formal claim is accepted unless Lean elaborates the definitions and proofs without `sorry`, `admit`, or unapproved axioms.
2. **Mediated via CMIR (No Free-Form Target Code):** Directly verifying arbitrary Rholang or systems code produced by an LLM requires formalizing an entire runtime. Instead, consensus logic is synthesized in `CMIR`—a small, canonical, evidence-carrying rewrite/message-passing IR defined in Lean—and compiled mechanically to `MeTTa-IL` and `RholangCore`.
3. **Weighted Certificate Collectors (`WCert`), Not Fixed Joins:** In PoR-weighted consensus, any sufficiently heavy subset of eligible committee members can cross a threshold. Therefore, threshold finality compiles to a stateful **Weighted Certificate Collector (`WCert`)** rather than a static fixed-arity join pattern (which only applies to the unit-weight unanimity special case).
4. **Integer Cross-Product Arithmetic Only:** Floating-point arithmetic is strictly prohibited in consensus logic. All rational threshold checks $\theta = \theta_{\text{num}} / \theta_{\text{den}}$ ($\theta_{\text{den}} > 0$) are evaluated using exact integer cross-multiplication:
   $$w_e(A) \cdot \theta_{\text{den}} > \theta_{\text{num}} \cdot W_e$$

---

## 2. Architecture & Artifact Stack

Information and trust flow strictly downward through a layered architecture with acyclic Lean imports:

```text
[0] Human-Reviewed Protocol Intent (docs/spec/)
       │  (Trusted boundary: humans approve protocol meaning & assumptions)
       ▼
[1] CMSpec — Abstract Relational Specification (CordialMiners/Spec/)
       │  (Pure math predicates & theorem statements; NO algorithms or queues)
       ▼
[2] CMRef — Executable Lean Reference Model (CordialMiners/Ref/)
       │  (Total, deterministic Lean functions proved to satisfy CMSpec)
       ▼
[3] T_rec  ◄─── α (abstraction map) ───  T_fine
    (Coarse Rewrite Theory)              (Fine Evidence Rewrite Theory)
       │                                    │
       └────────── Route Agreement ─────────┘
                                            ▼
[4] CMIR — Verified Intermediate Representation (CordialMiners/CMIR/)
       │  (Typed finite facts, guarded rules, resource footprints, Lab_V / Lab_τ)
       ▼
[5] Target-Code Generation (targets/generated/)
       ├──► MeTTa-IL (guarded rewrite rules & atoms)
       └──► RholangCore (linear state cells, finite joins, WCert engines)
       │
       ▼
[6] Test-Network Simulator & TyLAA Diagnostics (CordialMiners/Sim/)
          (Adversarial stress runs, runtime monitors, target-trace replay)
```

---

## 3. Repository Layout

```text
cordial-miners-lean/
├── lakefile.lean                 # Lake build configuration (enforces acyclic imports)
├── lean-toolchain                # Pinned Lean 4 toolchain version
├── docs/
│   ├── spec/                     # Human-controlled protocol specs (agents cannot auto-edit)
│   ├── design-notes/             # Architecture notes & rejected alternatives
│   └── review/                   # Signed gate packets & human signoff checklists
├── CordialMiners/
│   ├── Foundation/               # Generic math: FinsetWeight, RationalThreshold, Prefix, Trace
│   ├── Spec/                     # Abstract relational specs (CMSpec)
│   ├── Ref/                      # Executable Lean reference functions (CMRef)
│   ├── Trec/                     # Coarse operational rewrite theory
│   ├── Tfine/                    # Fine evidence-level rewrite theory + alpha simulation
│   ├── CMIR/                     # Verified rewrite/message-passing IR & refinement proofs
│   ├── Extract/                  # Compilers/printers to MeTTa-IL & RholangCore
│   ├── Sim/                      # Lean-executable finite network simulator & monitors
│   ├── Tests/                    # Unit, property, and regression tests
│   └── Proofs/                   # Cross-module theorem aggregation (RouteAgreement, E2E)
├── cmir/                         # CMIR schemas, examples, and generated manifests
├── targets/
│   ├── rholang-core/             # Restricted RholangCore subset grammar & semantics
│   ├── metta-il/                 # MeTTa-IL rewrite schemas
│   └── generated/                # Compiler-emitted target code (do not hand-edit)
├── scripts/
│   ├── setup/                    # Toolchain & ASCII/no-sorry verification scripts
│   ├── build/                    # Lean, CMIR, target, and doc build drivers
│   ├── experiments/              # Single-command runners for EXP00 through EXP07
│   ├── sim/                      # Trace replay & counterexample minimization scripts
│   ├── checks/                   # Manifest, acceptance, performance, and TyLAA checkers
│   └── ci/                       # CI pipelines (ci-fast, ci-proofs, ci-sims, ci-all)
├── prompts/                      # Versioned LLM system, module, repair, and review prompts
└── artifacts/
    ├── proof-logs/               # Lean build outputs & theorem status summaries
    ├── run-logs/                 # Simulator & target-runtime execution logs
    ├── reports/                  # theorem_status.toml & generated review packets
    └── counterexamples/          # Minimized failing traces for the repair loop
```

---

## 4. Core Implementation Contracts (`IC1–IC16`)

Every module must satisfy the protocol's invariants:

* **Immutable Snapshots (`IC1`):** Every wave/epoch binds to a frozen `CommitteeSnapshot` (`snapshotId`, `committee`, `weight`, `totalWeight`, `threshold`, `leaderPolicyId`). Slashing or weight updates apply **only to future snapshots**—never retroactively.
* **Blocklace DAG Validity (`IC2`):** Accepted local blocklaces are finite, parent-closed, acyclic DAGs of validly signed blocks. Blocks with missing parents are buffered, never inserted.
* **Equivocation & Exclusion (`IC4`):** Conflicting blocks in the same slot or conflicting approvals in the same wave generate verifiable `EquivEvidence`, excluding the participant and zeroing their weight in future snapshots.
* **Weighted Certificate Collector (`IC5–IC6`):** Deduplicates signers, accumulates integer weights, and emits canonical `ThresholdCert` objects. Self-enforcing safety is guaranteed by the **Weighted-Overlap Lemma**:
  $$wt(A) > \theta W \;\land\; wt(B) > \theta W \implies wt(A \cap B) > (2\theta - 1)W$$
* **Conditional Health-Gated Finality (`IC7`):** Fast-path finality (`FinalCond(v, h, sid)`) must carry an explicit health certificate `ImplHealthF(h)` and relies on a human-reviewed `HealthSound(P)` assumption. Raw booleans (`HealthF = true`) are forbidden.
* **Final-Leader Certificates (`IC8`):** Leader anchors require nested weighted evidence (`ApprovesBlock` $\to$ `RatCert` $\to$ `SuperRatCert` $\to$ `FLCert`) that persists monotonically under blocklace extension.
* **Deterministic $\tau_{\text{ord}}$ & Output Prefix Discipline (`IC9–IC10`):** Pure, total topological ordering (`xsort`) with canonical tie-breaking. Cached $\tau_{\text{ord}}$ must be proved extensionally equal to from-scratch $\tau_{\text{ord}}$. Published deltas must strictly extend prior prefixes ($\sigma_{\text{old}} \le \sigma_{\text{new}}$).
* **Non-Starving Dissemination (`IC3, IC11`):** Priority heuristics optimize latency, while a reserved FIFO fair lane ($K_{\text{fair}} \ge 1$) and peer deficit scheduling guarantee starvation-free delivery.
* **Fair Multi-Wave Scheduler (`IC12`):** Wave-isolated state cells, bounded task slices with resumable cursors, positive class quotas, and deficit round-robin fairness.
* **TyLAA Concurrency Diagnostics (`IC14`):** Generated concurrent systems must pass checks for **Guardedness** (well-founded internal measures), **Local Confluence & Visible Determinism**, **Symmetric History Determinacy (SHD)** via append-only audit logs, and sparse **Dependency Graph** recovery.

---

## 5. Staged Experiment Roadmap (`EXP00` – `EXP07`)

Development proceeds strictly through eight gated milestones. Later experiments cannot be marked `PASS` until prerequisite gates are satisfied:

| ID | Milestone | Core Deliverables & Proof Obligations |
| :--- | :--- | :--- |
| **`EXP00`** | **Scaffolding & Foundation** | Repo layout, acyclic `lakefile.lean`, `FinsetWeight` (`weighted_overlap`), `Prefix`, `Snapshot`, `theorem_status.toml`, and CI placeholder checks. |
| **`EXP01`** | **One-Wave `WCert` Kernel** | `WCert` state machine, collector invariant preservation, soundness, fair-delivery completeness, and no-conflicting-threshold-finals theorem + target replay. |
| **`EXP02`** | **Blocklace & Equivocation** | Block header validation, missing-parent buffering, DAG closure & acyclicity proofs, reachability (`Observes`), `ApprovesBlock`, and `EquivEvidence` soundness. |
| **`EXP03`** | **Final-Leader Certificates** | Weighted `RatCert`, `SuperRatCert`, and `FLCert` construction, snapshot binding, and persistence under blocklace extension. |
| **`EXP04`** | **Deterministic $\tau_{\text{ord}}$** | Canonical leader selection, deterministic `xsort`, pure vs. cached $\tau_{\text{ord}}$ equivalence, prefix monotonicity under `WLeaderSafe`, and prefix-extension guards. |
| **`EXP05`** | **Dissemination & Priority** | Package builder, knowledge estimates (`KnownEst`), missing-parent repair, and 2-lane (priority + FIFO fair) non-starvation theorems. |
| **`EXP06`** | **Multi-Wave Scheduler** | Wave-isolated state cells, bounded resumable task slices, wave non-starvation, persistent task completion, and output-prefix enforcement. |
| **`EXP07`** | **Integrated System & `TyLAA`** | Full composition (`T_rec`, `T_fine`, `CMIR`, `MeTTa-IL`/`RholangCore`), OSLF/TyLA/TyLAA checkers, and 13 adversarial network scenarios (`S0–S12`). |

---

## 6. Coding-Agent Operating Rules & Issue Discipline

When opening or working on issues in this repository, all human contributors and AI coding agents must adhere to the following rules:

1. **One-Way Import Hierarchy:**
   `Foundation` $\to$ `Spec` $\to$ `Ref` $\to$ `Trec` $\to$ `Tfine` $\to$ `CMIR` $\to$ `Extract` $\to$ `Sim` $\to$ `Tests` $\to$ `Proofs`. Never introduce reverse imports.
2. **Never Weaken Specifications Silently:** Agents may not edit `docs/spec/`, alter theorem statements in `CordialMiners/Spec/`, or introduce `axiom`/`sorry` to make a proof pass. If a theorem is unprovable or underspecified, file a **Spec-Change Proposal** (`docs/review/`) and halt for human signoff.
3. **Separate Definitions from Proofs:** Keep data structures and executable functions in definition modules (`Spec/`, `Ref/`) and proof scripts in theorem/proof modules (`Proofs/`).
4. **Explicit Trusted Boundaries:** Any reliance on external cryptography (`CryptoInterface`), network delivery assumptions (`EventuallyDelivered`), health-policy soundness (`HealthSound`), or unformalized target runtimes must be explicitly tagged in `artifacts/reports/theorem_status.toml`.
5. **Counterexample-Driven Repair:** Every failing test or simulator monitor violation must be minimized into `artifacts/counterexamples/` and converted into a permanent regression test before patching.

---

## 7. Quickstart Commands

```bash
# Verify toolchain, repository structure, and ASCII/no-sorry rules
make setup
make ci-fast

# Build all Lean 4 modules
make lean

# Run individual staged experiments
make exp0
make exp1 CM_SEED=42 CM_TARGET=all
make exp2 CM_SEED=42 CM_NODES=7

# Run TyLA / TyLAA structural and refinement diagnostics
make tylaa

# Run full CI acceptance suite
make ci-all
```