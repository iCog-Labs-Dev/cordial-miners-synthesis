# Pipeline and experiment roadmap

Source: §§5–7 of the [plan](https://drive.google.com/file/d/1rgsoccJDTiB6CGezuXqQebaQmcyAn9H7/view).

## Artifact path

The intended path is human-reviewed protocol intent → `CMSpec` → executable `CMRef` → coarse and fine semantics with an abstraction map → `CMIR` → restricted RholangCore and/or MeTTa-IL. Each connection requires the appropriate proof, checker, replay, or explicitly recorded trust boundary. Simulation exercises behavior and assumptions across layers; it does not itself establish full refinement.

## Staged experiments

| Stage | Focus | Main question |
| --- | --- | --- |
| 0 | Setup and Lean scaffolding | Can the foundations, build, registry, and minimal simulator run? |
| 1 | One-wave weighted collector | Can certificates be collected soundly and complete under fair delivery? |
| 2 | Blocklace and equivocation | Are validation, parent closure, acyclicity, and evidence handled correctly? |
| 3 | Final-leader certificates | Can the nested evidence be constructed and checked? |
| 4 | Deterministic ordering | Does ordering respect the contract and preserve prefixes under its assumptions? |
| 5 | Dissemination | Do validation, repair, priority, and fair service compose? |
| 6 | Multi-wave scheduling | Do bounded tasks and fair scheduling provide the stated progress? |
| 7 | Integration | Do the pieces compose, replay, and pass the relevant structural and scenario gates? |

Experiment 0 calls for a clean Lean build, arithmetic/prefix/finite-set smoke tests, empty and one-event simulator traces, the artifact directories, and a machine-readable theorem registry. The source calls for human review of the layout and registry before protocol-specific modules proceed. These are targets, not a claim that the current repository satisfies them.

## Simulation

Scenarios should declare their network, fault, adversary, and fairness assumptions, use reproducible inputs, and monitor safety and prefix properties. Measure latency, throughput, bandwidth, duplicate sends, scheduling delay, and other relevant quantities with their distributions and limitations. Preserve counterexamples as regression inputs and distinguish finite observed progress from a liveness proof.
