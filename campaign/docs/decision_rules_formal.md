# Formalisation of the decision rules (campaign S2)

Notation. For an oracle with evidence $H$, $p = \hat P(V=\textsc{valid}\mid H)$ is the fused, calibrated probability;
$\kappa(p)=\max(p,1-p)$ its confidence; $\hat v(p)=\mathbb 1[p\ge 1/2]$ the verdict. A threshold $\tau$ yields the
decision indicator $\delta_\tau = \mathbb 1[\kappa(p)\ge\tau]$ (otherwise HUMAN_REVIEW) and the error indicator
$e = \mathbb 1[\hat v(p)\neq V]$.

Two different risks must not be confused:

* **Unconditional wrong-decision probability (joint risk)**: $R_J(\tau)=P(\delta_\tau=1,\ e=1)$ — fraction of *all*
  oracles that receive a wrong automatic decision.
* **Selective (conditional) risk**: $R_S(\tau)=P(e=1\mid\delta_\tau=1)=R_J(\tau)/\mathrm{Cov}(\tau)$ with
  $\mathrm{Cov}(\tau)=P(\delta_\tau=1)$.
  $R_J\le R_S$ always; a bound on $R_J$ says nothing about $R_S$ when coverage is small.

**Rule `fixed`** (v1): smallest $\tau$ whose empirical selective risk on inner out-of-fold values is $\le 0.10$.

**Rule `crc`** (conformal-risk-control *form*): with inner out-of-fold calibration values $(p_j,V_j)_{j=1}^n$ and the
loss $L_j(\tau)=\delta_\tau(p_j)\,e_j\in\{0,1\}$, which is non-increasing in $\tau$, choose
$$\hat\tau=\inf\Big\{\tau:\ \tfrac{n}{n+1}\hat R_J(\tau)+\tfrac{1}{n+1}\le\alpha\Big\},\qquad \hat R_J(\tau)=\tfrac1n\sum_j L_j(\tau),\ \alpha=0.05 .$$
If the calibration and test pairs were exchangeable *and* the scores came from the same fixed model, the
conformal-risk-control theorem (Angelopoulos et al., 2024) would give $E[L_{n+1}(\hat\tau)]\le\alpha$, i.e. a bound
on the **joint** risk $R_J$, not on the selective risk.

**Why no guarantee is claimed.** (i) Oracles are grouped (bug components, shared assertion sites); calibration
and test oracles are not exchangeable at the oracle level. (ii) The calibration scores are inner out-of-fold values of
models trained on subsets, while test scores come from the model refitted on all training data. (iii) The fusion layer
is fitted on the same inner values used for $\hat\tau$. Empirically (EXP-S2-04, F_simplex, 15 test folds) the mean
test joint risk is 0.055 and exceeds $\alpha=0.05$ in 5 of 15 folds (33 %); the rule is therefore reported as a
heuristic threshold-selection rule. A valid group-level version would require calibrating on held-out *components*
with a single fixed model and treating a component's mean loss as the exchangeable unit; this is listed as future work.

**Bayes cost rule.** With hypothetical costs $(c_{FA},c_{FR},c_{HR})$:
$d^*=\arg\min\{c_{FA}(1-p),\ c_{FR}\,p,\ c_{HR}\}$ over (ACCEPT, REJECT, HUMAN_REVIEW); BUG_FINDING is the
REJECT-verdict branch replaced by ACCEPT-verdict when the test fails on the implementation (structural rule, unchanged).
It needs calibrated $p$ and no tuning; its optimality is relative to the stated costs only.

**Matched coverage (primary endpoint).** For comparison at equal workload, the $c$-fraction of most confident oracles
of each evaluated set is decided (label-free threshold on the evaluated scores); FAR = accepted invalid / all invalid.
