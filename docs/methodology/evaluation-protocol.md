# Evaluation protocol (frozen before final runs)

1. Unit of independence: bug *component* (union-find over shared trigger test methods and focal methods).
2. Outer: repeated component-grouped 5-fold CV, R = 3, seed 20261221 (+101·r + k for inner seeds).
3. Inner: grouped 4-fold CV on the training part → out-of-fold decision values used to choose the model family
   (LR+TF-IDF, LR scalar, shallow GBM; simpler family kept unless log-loss improves by >1 %), C ∈ {0.1, 1, 10},
   Platt scaling (kept only with positive slope) and the abstention threshold τ (smallest τ with OOF selective risk ≤ 0.10).
4. Baseline thresholds (B2 coverage, B3 mutation) are learnt on the training part by macro-F1.
5. External data are never used for any choice; external models are trained once on all GO-D4J/Lang oracles.
6. Every method sees the same instances in every fold. Negative results and exclusions are kept.

Deviation log: R reduced from 5 to 3 before the final run for compute reasons (two CPU cores);
B3 includes oracles whose mutants were all stillborn with a mutation score of 0 (decided before the final run).
