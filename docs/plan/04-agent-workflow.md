# Agent workflow and acceptance

Source: §8 and Appendix A of the [plan](https://drive.google.com/file/d/1rgsoccJDTiB6CGezuXqQebaQmcyAn9H7/view).

## Work loop

1. Identify the requested artifact, governing contract, dependencies, and assumptions. If the required semantics are missing or inconsistent, document the issue instead of inventing or silently changing them.
2. Implement a small checkable unit, preserving the direction from abstract specification to implementation.
3. Run the relevant Lean build, registered tests, refinement checker, or replay. Record the command and evidence.
4. Classify failures. Preserve meaningful counterexamples, distinguish assumption violations from bugs, and repair the actual cause without weakening the contract.
5. Report changed artifacts, status, checks, assumptions, trusted boundaries, and remaining obligations.

The source uses statuses including `draft`, `lean-compiles`, `proved`, `executable`, `tested`, `refines`, `trusted-boundary`, `blocked`, and `rejected`. A theorem is `proved` only when its proof has no hidden admission or undeclared trusted assumption. Compilation, testing, proof, and refinement are separate claims.

## Boundaries

Keep certificate evidence auditable and assumptions explicit. Do not equate implementation health evidence with semantic health without a policy-soundness assumption. Do not change conflict, snapshot, threshold, final-leader, ordering, fairness, or target-semantics meaning merely to make code pass. Report suspected specification issues for human review. Human reviewers decide protocol adequacy and approve relevant assumptions, trusted boundaries, and public claims.

Acceptance is staged: written contract and obligations; Lean elaboration with placeholders disclosed; reference tests; refinement checks; target replay or an explicit runtime boundary; simulation and regression results; and the applicable human review. The detailed gates and obligations depend on the artifact and experiment.
