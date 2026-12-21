# Submission readiness — IEEE Access (Q1) — after S2

| Criterion | State | Evidence / gap |
|---|---|---|
| Originality and gap analysis | adequate | G1–G5; 15 recent indexed references |
| Formalisation consistent with code | adequate; late fusion and decision rules formalised (docs/decision_rules_formal.md), to be moved into the manuscript | D12 |
| Effectiveness on development data | late fusion better than v1 on AURC, coverage, risk; FAR@0.40 gain borderline (p = 0.075) | EXP-S1, EXP-S2-03 |
| External generalisation (executed labels) | **mixed / negative**: no valid-oracle rejection errors, but higher review workload for the candidate; no discrimination without execution (E4) | EXP-S2-05 |
| Genuine LLM oracles | 168 labelled (2 corpora, 1 model); 3 genuine invalid out of 213 executed → FAR on genuine LLM oracles **not established**; red-but-valid preservation **supported** | D14 |
| Statistics | cluster bootstrap, Holm, matched coverage; seed sensitivity and learning curves pending | NEXT_RUN 3 |
| Reproducibility | strong (frozen tags, hashes, write-once confirmatory run, adapters with tests) | Docker build still unverified |
| Verdict | **not ready for a Q1 claim of superiority**; a credible IEEE Access paper is possible if framed around (i) the verdict/action separation and red-but-valid preservation on genuine LLM tests, (ii) late fusion on development data, (iii) the documented negative findings (graph indistinguishability, mutation anti-correlation, threshold transfer) as experimentally supported insights | — |
