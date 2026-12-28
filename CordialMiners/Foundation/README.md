# Foundation

Generic mathematical foundations. Nothing here may mention approvals,
certificates, leaders, or blocklaces (Obligation E.2).

| Module | Obligations | Contents |
| --- | --- | --- |
| `Basic.lean` | | Placeholder. |
| `WeightOverlap.lean` | FOUND-04, FOUND-05 | Weighted inclusion-exclusion, the weighted-overlap lemma, and `overlap_not_subset`, the form quorum-intersection proofs use. |

Thresholds `num / den` are compared by integer cross-multiplication:
`wt(A) > (num / den) * W` is written `A.sum w * den > num * W`.
