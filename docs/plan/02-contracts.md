# Implementation contracts

Source: §4 of the [plan](https://drive.google.com/file/d/1rgsoccJDTiB6CGezuXqQebaQmcyAn9H7/view). This is a navigation summary; use the full contract and its theorem obligations for implementation.

| Contract | Main requirement |
| --- | --- |
| IC1 | Bind parameters and weights to immutable snapshots; apply changes to future snapshots. |
| IC2 | Preserve signed block validity, parent closure, and acyclicity. |
| IC3 | Disseminate valid blocks safely, with liveness under stated delivery and fairness assumptions. |
| IC4 | Detect equivocation with evidence; distinguish exclusion from slashing and respect snapshot timing. |
| IC5 | Collect valid, distinct approvals and produce checkable weighted threshold certificates. |
| IC6 | Prove conflicting threshold finals impossible under the stated overlap, adversarial-weight, and honesty assumptions. |
| IC7 | Attach health evidence to conditional finality and expose the health-soundness assumption. |
| IC8 | Construct evidence-bearing final-leader certificates from the required nested ratification relations. |
| IC9 | Compute ordering deterministically with canonical choices and a valid topological order. |
| IC10 | Publish only extensions of the existing ordered prefix. |
| IC11 | Allow priority dissemination only under admissibility and non-starvation conditions. |
| IC12 | Schedule multiple waves fairly using bounded work and explicit progress assumptions. |
| IC13 | Relate fine and coarse steps through the stated refinement and abstraction obligations. |
| IC14 | Apply TyLAA structural diagnostics and report their actual scope. |
| IC15 | Exercise reproducible simulator scenarios, monitors, and performance metrics. |
| IC16 | Record assumptions, trusted boundaries, proof status, and review requirements. |

Threshold comparisons must use the exact inequality and arithmetic specified for the relevant certificate. Preserve the distinction between historical snapshots and live state, evidence and bare facts, conditional and threshold finality, and testing and proof.
