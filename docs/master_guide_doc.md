# PoR-Weighted Cordial Miners: Executable Implementation Reference & Specification Blueprint

**Normative Source:** Distilled from *LLM + Lean Guided Synthesis and Verification of PoR-Weighted Cordial Miners* (Goertzel & GPT-5.5-Pro, May 2026)  
**Target Stack:** Lean 4 (`CMSpec` $\to$ `CMRef` $\to$ $T_{\text{rec}}, T_{\text{fine}}$) $\to$ `CMIR` $\to$ `CodeIR` $\to$ `MeTTa-IL` & Restricted `RholangCore` + Finite Test-Network Simulator (`SimNet`) & `TyLAA` Checkers.

---

## 1. Core Architectural Mandates & Non-Negotiable Rules

1. **LLM Proposes, Lean Disposes:** Coding agents (Codex, Claude Code, etc.) generate definitions, executable reference functions, proof scripts, `CMIR` rules, target code, and simulator scenarios. **Lean 4** and the automated checkers decide acceptance. Agents must **never** weaken theorem statements, edit `docs/spec/`, or smuggle unapproved `sorry` / `admit` / `axiom` declarations to make builds pass.
2. **Mediated Synthesis via `CMIR`:** Never generate free-form Rholang or systems code directly from natural language. All consensus logic must be synthesized in **`CMIR`** (a finite, typed, evidence-carrying rewrite/message-passing IR inside Lean), proved to refine `CMSpec`, and compiled mechanically through `CodeIR` into `MeTTa-IL` and restricted `RholangCore`.
3. **Weighted Certificate Collector (`WCert`), Not Fixed Joins:** In Proof-of-Reputation (PoR) consensus, any sufficiently heavy subset of eligible committee members can cross a threshold. Fixed-arity Rholang joins (`for(y1 <- p1 & ... & yn <- pn)`) are valid **only** in the unit-weight unanimity special case ($\theta = (n-1)/n$). All general weighted thresholds must compile to a stateful **`WCert` collector**.
4. **Integer Cross-Product Arithmetic Only:** Floating-point arithmetic is strictly prohibited in consensus-critical paths. Rational thresholds $\theta = \theta_{\text{num}} / \theta_{\text{den}}$ ($\theta_{\text{den}} > 0$) are evaluated strictly via integer cross-multiplication:
   $$w_e(A) \cdot \theta_{\text{den}} > \theta_{\text{num}} \cdot W_e$$
5. **Immutable Snapshot Discipline:** Every semantic judgment (approvals, certificates, slashing eligibility, `FLCert`, $\tau_{\text{ord}}$, conditional finality) must bind to an immutable `snapshotId`. Slashing or reputation updates apply **only to future snapshots**, never retroactively.
6. **Tagged Finality Provenance:** Threshold finality (`FinalThresh`) is self-enforcing via arithmetic weight overlap. Conditional fast-path finality (`FinalCond(v, h, sid)`) is **assumption-carrying**, must carry an explicit health certificate `ImplHealthF(h)` (never a raw boolean), and depends on a human-reviewed `HealthSound(policy)` assumption.

---

## 2. Layered Artifact Pipeline & Strict Import Hierarchy

Imports in Lean 4 (`namespace CordialMiners`) must remain strictly acyclic and flow in one direction only:

```text
Foundation ──► Spec ──► Ref ──► Trec ──► Tfine ──► CMIR ──► Extract ──► Sim ──► Tests ──► Proofs
```

| Layer | Directory | Role & Contents | Authority & Verification Standard |
| :--- | :--- | :--- | :--- |
| **0. Intent** | `docs/spec/*.md` | Human-reviewed protocol contracts & checklists. | **Human-controlled.** Agents cannot modify directly. |
| **1. `CMSpec`** | `CordialMiners/Spec/` | Abstract relational definitions (`Block`, `ClosedBlocklace`, `ValidThresholdCert`, `FLCert`, `tauPrefix`) & theorem statements. No queues/caches. | **Human-reviewed Lean.** Frozen at Spec Gate. |
| **2. `CMRef`** | `CordialMiners/Ref/` | Total, deterministic, executable Lean reference functions (`collectorStep`, `insertBlockOrBuffer`, `tauOrdPure`, `tauOrdCached`, `schedulerStep`). | **Lean-proved** sound/equal to `CMSpec` relations. |
| **3. $T_{\text{rec}}, T_{\text{fine}}$** | `CordialMiners/Trec/`, `Tfine/` | $T_{\text{rec}}$: coarse conceptual steps (`Propose`, `CertThresh`, `Final`, `FinalLeader`, `OrderedPrefix`). $T_{\text{fine}}$: evidence-level steps. | **Forward simulation** via abstraction map $\alpha : T_{\text{fine}} \to T_{\text{rec}}$ (every fine step is $\alpha$-silent or maps to a $T_{\text{rec}}$ path). |
| **4. `CMIR`** | `CordialMiners/CMIR/` | Typed finite fact maps, append-only logs, guarded rewrite rules, resource footprints, and visible/internal labels ($\text{Lab}_V \sqcup \text{Lab}_\tau$). | **Lean-proved** well-formedness, invariant preservation, and refinement to $T_{\text{fine}}$. |
| **5. `Extract`** | `CordialMiners/Extract/` | Deterministic `CodeIR` encoder + pretty-printers & parsers for `MeTTa-IL` and `RholangCore`. | **Level 1:** Generated from verified `CMIR` + trace replay.<br>**Level 2/3:** Lean target semantics + parser round-trip. |
| **6. `SimNet`** | `CordialMiners/Sim/` | Deterministic finite transition simulator, adversary fault injectors, runtime monitors, and metric calculators. | **Empirical & Bounded:** Checks finite traces, replays target logs into `CMIR`, and surfaces counterexamples. |
| **7. `Proofs`** | `CordialMiners/Proofs/` | Top-level theorem aggregation (`RouteAgreement`, `EndToEndSafety`, `EndToEndLiveness`). | **Lean-proved** (no `sorry`), with explicit assumption tags. |

---

## 3. Core Data Types & Mathematical Schemas (Lean / `CMIR` Contract)

### 3.1 Foundational Types & Snapshots (`Foundation` & `Spec.Snapshot`)
* **Identifiers:** Abstract types with `DecidableEq` and canonical `LinearOrder`: `Participant`, `Wave`, `Epoch`, `Round`, `Slot`, `Hash`, `Payload`, `Value`, `Signature`, `SnapshotId`, `CertId`, `PolicyId`, `Tick`.
* **Rational Threshold & Weight Arithmetic:**
  ```lean
  abbrev Weight := Nat
  structure Ratio where
    num : Nat
    den : Nat
    den_pos : den > 0

  def wt [DecidableEq P] (w : P -> Nat) (A : Finset P) : Nat := A.sum w
  def thresholdPassed (R W : Nat) (theta : Ratio) : Prop := R * theta.den > theta.num * W
  ```
* **Weighted-Overlap Lemma (`FOUND-05`):** For $A, B \subseteq C_e$, if $wt(A) > \theta W$ and $wt(B) > \theta W$, then:
  $$wt(A \cap B) = wt(A) + wt(B) - wt(A \cup B) > (2\theta - 1)W$$
  Under adversarial/equivocating weight bound $w_e(\text{Byz}) \le (2\theta - 1)W_e$, any two threshold-heavy sets share at least one honest participant.
* **Immutable Snapshot:**
  ```lean
  structure CommitteeSnapshot where
    snapshotId     : SnapshotId
    epoch          : Epoch
    committee      : Finset Participant
    weight         : Participant -> Weight
    totalWeight    : Weight              -- Invariant: totalWeight = wt weight committee
    threshold      : Ratio
    leaderPolicyId : PolicyId
  ```

### 3.2 Cryptographic Boundary (`CryptoInterface`)
Cryptographic primitives are abstracted behind an explicit trusted boundary (`trusted_boundary = "crypto"`), domain-separated across blocks, approvals, and packages:
```lean
structure CryptoInterface where
  verifyBlockSig    : Participant -> Hash -> Signature -> Bool
  verifyApprovalSig : Participant -> Hash -> Signature -> Bool
  verifyPackageSig  : Participant -> Hash -> Signature -> Bool
```
*(In `CMRef` and finite Lean simulations, instantiate with deterministic injective structural encodings; in `RholangCore`/`MeTTa-IL`, bind to native runtime hash/signature built-ins over canonical byte serializations.)*

### 3.3 Blocklace DAG & Equivocation (`IC2`, `IC4`, Appendix H)
* **Block & Blocklace:**
  ```lean
  structure Block where
    creator    : Participant
    wave       : Wave
    round      : Round
    slot       : Slot        -- Default: (creator, wave, round)
    parents    : Finset Hash
    payloads   : Finset Payload
    bodyHash   : Hash
    blockHash  : Hash
    signature  : Signature
    snapshotId : SnapshotId
  ```
* **Closed Blocklace Invariant (`ClosedBlocklace L`):**
  1. `L` is finite and canonical (`UniqueHashes`: distinct blocks have distinct `blockHash`).
  2. `ParentClosed L`: $\forall b \in L, \forall h \in b.\text{parents}, h \in \text{hashes}(L)$.
  3. `AcyclicParents L`: The parent pointer graph $G_L$ has no directed cycles.
  4. $\forall b \in L, \text{ValidBlockHeader}(b)$.
  5. **Monotonicity:** Accepted blocklaces grow monotonically ($L(t) \subseteq L(t+1)$); garbage collection/pruning is excluded from the base experiment.
* **Buffering State Machine (`H.8`):** Incoming blocks with `M = parents(b) \ hashes(L) ≠ ∅` are placed in `BufferedBlock(b, M)` and emit `WantParents(M)`—**never** inserted into `L` until all parents arrive and resolve `M = ∅`.
* **Observation, Conflict & Block Approval:**
  * `Observes L a b`: Reflexive-transitive reachability from newer block `a` to ancestor block `b` via parent pointers. `Closure L a = {b ∈ L | Observes L a b}`.
  * `ConflictBlock b b'`: `b.creator = b'.creator ∧ b.slot = b'.slot ∧ b.blockHash ≠ b'.blockHash`.
  * `EquivEvidence`: Canonicalized pair `(canonMin(b, b'), canonMax(b, b'))` proving `ConflictBlock b b'`. Triggers `Excluded` / `Slashed` ($w(p) = 0$ in future snapshots).
  * `ApprovesBlock L a b`: `Observes L a b ∧ ¬∃ b' ∈ L, Observes L a b' ∧ ConflictBlock b b'`. *(Computed as a pure query over an immutable snapshot to avoid non-monotonic negation in rewrite rules.)*

### 3.4 Weighted Certificate Collector (`WCert` — `IC5`, `IC6`, Appendix G)
* **Collector State & Invariant:**
  ```lean
  structure WCertState where
    signers     : Finset Participant
    evidence    : Participant -> Option ApprovalEvidence
    accWeight   : Nat
    done        : Bool
    emittedCert : Option CertId
  ```
  *Invariant:* `signers ⊆ snap.committee`, `dom(evidence) = signers`, `accWeight = wt snap.weight signers`, and every stored signature verifies for `(wave, value, snapshotId)`.
* **One-Shot Canonical Transition (`G.6–G.7`):**
  On `ApprovalMsg(e, v, p, sigma, sid)`: reject if `done`, `sid ≠ snap.snapshotId`, `v ≠ candidate`, `p ∉ committee`, `p ∈ signers` (duplicate), `¬eligible(p)`, or `¬verifyApprovalSig`. Otherwise insert `p` canonically, add `snap.weight(p)` to `accWeight`, and if `accWeight * snap.threshold.den > snap.threshold.num * snap.totalWeight`, emit `CertThresh(e, v, signers, evidence, sid)` (using set-canonical ordering of `signers` for local confluence) and set `done := true`.

### 3.5 Final-Leader Certificates (`FLCert` — `IC8`, Appendix I / `D.10`)
Final leaders are never bare booleans; they are three-tier nested weighted certificates:
1. **`RatCert(anchorHash, targetHash, snapshotId, witnessBlocks)`:** Inside `Closure(anchorHash)`, distinct eligible creators of `witnessBlocks` approve `targetHash` (`ApprovesBlock`) and cross $\theta_{\text{rat}}$.
2. **`SuperRatCert(targetHash, prefixHash, snapshotId, ratifierBlocks, innerCerts)`:** Distinct eligible creators of `ratifierBlocks` each hold a valid `RatCert` for `targetHash` and cross $\theta_{\text{super}}$.
3. **`FinalLeaderCert(wave, leaderHash, snapshotId, prefixHash, leaderPolicyId, superCert)`:** Proves `leaderHash` satisfies the snapshot's leader policy and holds a valid `SuperRatCert` in `prefixHash`. Persists monotonically under blocklace extension (`FL-05`).

### 3.6 Deterministic $\tau_{\text{ord}}$ & Output Prefix Discipline (`IC9`, `IC10`, Appendix J)
* **Canonical Keys:** `leaderKey(b) = blockKey(b) = (round(b), wave(b), hash(b), creator(b))`.
* **Pure Reference Algorithm (`J.6–J.7`):**
  1. `lastFinalLeader(L)`: Canonical maximum `leaderKey` among blocks in `L` with a valid `FLCert`. Returns `[]` if `None`.
  2. `previousRatifiedLeader(L, a)`: Canonical maximum `leaderKey` among `p ∈ Closure(a) \ {a}` with a valid `RatCert(a, p)`.
  3. `ApprovedFragment(L, a, X) = {b ∈ X | ApprovesBlock L a b ∧ ¬Excluded(b.creator)}`.
  4. `XSort(L, a, X)`: Iteratively extracts elements of `ApprovedFragment(L, a, X)` having no strict ancestors remaining in `S`, breaking ties via `canonical_min(M, blockKey)`.
  5. Recursive `τFrom(L, a)`:
     $$\tau_{\text{From}}(L, a) = \begin{cases} \text{XSort}(L, a, \text{Closure}_L(a)) & \text{if } \text{prev}(a) = \text{None} \\ \tau_{\text{From}}(L, p) \mathbin{++} \text{XSort}(L, a, \text{Closure}_L(a) \setminus \text{Closure}_L(p)) & \text{if } \text{prev}(a) = \text{Some}(p) \end{cases}$$
* **Cached Execution & Prefix Guard (`J.8`, `IC10`):**
  * `tauOrdCached(L, cache)` skips `cache.processedAnchors` and subtracts `cache.outputSet`, proved extensionally equal to `tauOrdPure(L)` (`TAU-07`).
  * **Output Guard (`Rule J6/J7`):** Before emitting a delta to `OutputBus`, check `Prefix(oldPrefix, newPrefix)`. If false, emit `TauSafetyViolation` and **halt publication**.

### 3.7 Priority Dissemination & Multi-Wave Scheduler (`IC11`, `IC12`, Appendices K & L)
* **2-Lane Priority Dissemination (`PrioDiss`):**
  * Eligible set: $\text{Eligible}_i(j, t) = \text{Prefix}_i(t) \setminus \text{KnownEst}_i[j] \setminus \text{SentConfirmed}_i[j]$.
  * Package builder takes $K_{\text{fair}}$ items from `FairQ[j]` (FIFO), $K_{\text{repair}}$ items from `RepairQ[j]`, and $K_{\text{prio}}$ items from `PrioQ[j]` (scored lexicographically by repair need, `FLCert` relevance, $\tau_{\text{ord}}$ frontier, cordiality, age, weight), applies `ParentFirst` closure and `MaxPerCreator` cap.
  * **Admissibility Mandate (`K.14`):** $K_{\text{fair}} \ge 1$ and peer quantum $q_{\min} > 0$ guarantee block and peer non-starvation (`PRIO-02`, `PRIO-03`).
* **Fair Multi-Wave Scheduler (`Sched-CMτ`):**
  * **Wave Isolation (`Invariant L.1`):** Tasks for wave $w$ may mutate only `WaveState(w)` plus append-only global audit/output logs.
  * **Priority + Deficit Round-Robin (`L.9`):** Each active runnable wave accrues `QuantumMin > 0` deficit credit per `SchedTick`. Tasks run for bounded slices $\le \text{MaxSliceBudget}$, yielding a resumable cursor with strictly decreasing well-founded `TaskMeasure` (`L-S6`). Critical task classes (`validation`, `dissemination`, `finalLeader`, `tauOrder`, `output`) each require positive class quotas (`AS6`).

---

## 4. `CMIR` Schema, Target Compilation & `TyLAA` Diagnostics

### 4.1 `CMIR` Rule Structure (Appendix F)
A `CMIRProgram` consists of canonical fact maps $F$, append-only logs $L$, and typed rules:
```lean
structure CMIRRule where
  ruleId        : RuleId
  moduleId      : ModuleId
  label         : Label
  visibility    : Visibility        -- Visible (Lab_V) | Internal (Lab_tau)
  reads         : Finset ResourceId
  writes        : Finset ResourceId
  sideCondition : State -> Bool
  effect        : State -> Option State
  alphaCase     : AlphaCase         -- silent | coarseStep | coarsePath | output | auditOnly | violation
  measureCase   : Option MeasureCase
  canonicality  : CanonicalityPolicy
  auditPolicy   : AuditPolicy
```

### 4.2 Target-Language Subsets (Appendix M)
* **`MeTTa-IL` Target:** Emits guarded rewrite rules `(=> (and Premise* SideCond*) Consequence*)` over canonical sorted atoms with stratified negation over snapshot-scoped facts (`module.metta`, `module-checks.metta`, `module-tests.metta`).
* **`RholangCore` Target:** Restricted AST (`Zero`, `Send`, `Receive`, `JoinReceive`, `New`, `Parallel`, `Match`, `Let`, `If`, `Call`, `EmitAudit`). Every mutable resource is an owned linear `stateCell` channel; threshold finality compiles to `WCertEngine` state reducers; arbitrary higher-order channels and unbounded searches are forbidden.

### 4.3 `OSLF` / `TyLA` & `TyLAA` Verification Checkers (Appendix O)
1. **`OSLF` / `TyLA` Reconstruction (`S0–S5`):** Verifies that the blue proof/type environment $E_{\text{blue}}$ exposes explicit process/step objects (`P`, `S`, `src`, `trg`), commutative-monoid state algebra, finite primitive redex generator coverage, modal $\beta$-reduction (threshold intro/elim reduces to `WCert` emission), and finite reachable support so $G(E_{\text{blue}}) \cong T_{\text{rec}}$.
2. **`TyLAA` Concurrency Diagnostics (`Y1–Y6`):**
   * **Guardedness (`G`):** Every internal step ($\text{Lab}_\tau$) strictly decreases a global lexicographic measure $M(s)$ (no infinite internal reduction chains between visible events).
   * **Local Confluence (`LC`) & Visible Determinism:** All internal critical pairs join modulo canonicalization/snapshots; each `(State, Lab_V)` pair has at most one next state.
   * **Symmetric History Determinacy (`SHD`):** Every visible event appends an immutable audit log entry (`BlockInsertLog`, `CertThreshLog`, `TauOutputLog`, `SchedulerDecisionLog`) so bisimilar end states have swap-equivalent visible histories.
   * **Dependency Graph (`DG`):** Extracted from `reads`/`writes` resource footprints, proving per-wave and per-peer independence.

---

## 5. Staged Implementation & Verification Roadmap (`EXP00` – `EXP07`)

Execute milestones strictly in sequence. Do not advance past a gate until required theorems elaborate without `sorry` and scenario monitors pass.

| Milestone | Lean Modules (`CordialMiners.*`) | Required Theorems (`Appendix E`) | Simulator Scenarios & Gate (`Appendix N / P`) |
| :--- | :--- | :--- | :--- |
| **`EXP00`**<br>*Scaffold* | `Foundation.Basic`, `FinsetWeight`, `Order`, `Prefix`, `Trace`, `Spec.Params`, `Spec.Snapshot` | `FOUND-01..10`, `SPEC-01..08`, `weighted_overlap`, `thresholdPassedBool` reflection | Repo layout, acyclic `lake build`, `check-no-forbidden-placeholders.sh`, `theorem_status.toml` initialized. |
| **`EXP01`**<br>*`WCert` Kernel* | `Spec.WeightedCertificate`, `Spec.ThresholdFinality`, `Ref.WeightedCollector` | `CERT-01..09`: `wcert_invariant_preserved`, `wcert_sound`, `wcert_complete_under_fair_delivery`, `no_conflicting_threshold_finals` | `S1` (random/dup/invalid approvals), `S2` (equivocating weight below/above bound). Target `WCert` replay matches `CMRef`. |
| **`EXP02`**<br>*Blocklace* | `Spec.Block`, `Blocklace`, `Observation`, `Equivocation`, `Ref.BlockValidator`, `EquivocationDetector` | `BL-01..09`: `insert_preserves_closed`, `insert_preserves_acyclicity`, `equiv_evidence_sound`, `excluded_persistent` | `S3` (out-of-order parent buffering), `S4` (same-slot block equivocation & future weight zeroing). |
| **`EXP03`**<br>*Final Leaders* | `Spec.FinalLeader`, `Ref.FinalLeaderDetector` | `FL-01..09`: `rat_cert_sound`, `super_rat_cert_sound`, `fl_cert_sound`, `fl_cert_persistent_under_extension` | `S5` (delayed ratifiers, duplicate creators rejected, canonical `FLCert` invariance under arrival order). |
| **`EXP04`**<br>*$\tau_{\text{ord}}$ Ordering* | `Spec.TauOrderSpec`, `Ref.TauOrder` | `TAU-01..12`: `tau_ord_total`, `tau_ord_deterministic`, `xsort_topological`, `tau_cache_correct`, `tau_prefix_monotone` | `S6` (pure vs. cached vs. indexed vs. target $\tau_{\text{ord}}$ equality; non-prefix output rejected with `TauSafetyViolation`). |
| **`EXP05`**<br>*Dissemination* | `Spec.DisseminationSpec`, `Ref.Dissemination`, `PriorityDissemination` | `DISS-01..07`, `PRIO-01..06`: `dissemination_completeness`, `fair_lane_block_non_starvation`, `peer_non_starvation` | `S7` (baseline delivery), `S8` (bandwidth-limited priority + spam; verify low-priority blocks are never starved). |
| **`EXP06`**<br>*Scheduler* | `Spec.SchedulerSpec`, `Ref.Scheduler` | `SCHED-01..11`: `wave_non_starvation`, `bounded_wave_service`, `persistent_task_completion`, `output_prefix_safety` | `S9` (24+ concurrent waves, bounded slices, resumable cursors, wave isolation verified). |
| **`EXP07`**<br>*Full Integration* | `Trec.*`, `Tfine.*`, `CMIR.*`, `Extract.*`, `Sim.*`, `Proofs.*` | `REF-01..08`, `TYLA-01..03`, `TYLAA-01..06`, `E2E-01..07`: `alpha_forward_simulation`, `code_refines_trec`, `tylaa_orthogonality` | `S0–S12` full suite (partitions, slashing storms, stale `ImplHealthF` false positives), `TyLAA` report `PASS`, target replay `PASS`. |

---

## 6. Counterexample-Driven Repair & CI Governance Protocol

1. **Failure Classification (`Appendix Q.13`):** Every failed build, proof, replay, or simulator monitor must be classified before patching:
   * *Lean Elaboration / Termination / Proof Failure* $\to$ Add helper lemma, well-founded measure, or refactor proof script; preserve public theorem signature.
   * *`CMIR` / Target Replay Mismatch* $\to$ Minimize trace (`counterexample.json`), fix `CMIR` rule or compiler pass; never hand-edit generated target files.
   * *Simulator Safety Violation* $\to$ Check whether scenario violated a declared assumption (`Expected fail` vs. `Unexpected fail`). If assumptions held, fix bug in `CMRef`/`CMIR`.
   * *Spec Inconsistency / False Theorem* $\to$ Halt autonomous edits and file `docs/review/spec-change-proposals/YYYYMMDD-<module>-<name>.md` for human approval.
2. **Mandatory CI Gates (`make ci-all`):**
   * ASCII-only check on LaTeX/reports/sources (`check_ascii.sh`).
   * Zero forbidden placeholders (`sorry`, `admit`, unapproved `axiom`) in `PROVED` modules (`check_no_sorry.sh`).
   * `lake build` across all 10 Lean namespace layers.
   * `CMIR` well-formedness & $\alpha$-classification check.
   * Target-code parser round-trip & replay check against `CMRef`.
   * Simulator safety monitors (`AcceptedBlockValid`, `BlocklaceClosed`, `NoConflictingThresholdFinals`, `OutputPrefixExtends`, `SlashedZeroWeight`, `HealthTaggedConditionalFinality`).