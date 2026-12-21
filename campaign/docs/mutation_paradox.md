# Structural test strength vs semantic oracle validity (campaign S3, Priority 6)

**Definitions.** For a test prefix $T$, an oracle $o$ and a program $P$, let $M(P)$ be the set of non-stillborn mutants
of the focal method. *Structural strength* $S(o;P)=|\{m\in M(P): o \text{ fails on } m\}|/|M(P)|$ is defined only
when $o$ passes on $P$ (otherwise failures are pre-existing). *Semantic validity* $V(o)=1$ iff $o$ holds on the
intended behaviour (operationalised by the fixed version $P^\star$). $S$ is a property of $o$ relative to the
*implementation*; $V$ is a property relative to the *specification*. Nothing ties them: an oracle that pins the exact
output of a faulty expression of $P$ has high $S(o;P)$ and $V(o)=0$.

**Observation (v1, GO-D4J Lang).** Among oracles passing on the buggy version with a score (326; 272 valid, 54 invalid),
$S$ ranks validity *inversely*: AUC 0.247, 95 % component-bootstrap CI [0.128; 0.496]; mean $S$ 0.256 (valid) vs 0.563
(invalid). Restricted to assertEquals: AUC 0.251. Six bugs contain both labels; in 4 of them the per-bug AUC is < 0.5.

**Root cause (construction).** All 54 invalid passing oracles are `obs` variants (expected value = observed buggy
output) created at *bug-revealing* assertion sites; no site contains both a passing valid and a passing invalid oracle.
The comparison therefore contrasts bug-revealing sites (expressions that depend on the faulty code, hence sensitive to
mutants of the focal method) with non-revealing sites. The anti-correlation is a site-selection effect of the dataset
construction, compatible with — but not evidence for — a general claim that wrong oracles are stronger.

**Not testable here.** A same-site comparison (obs variant vs its developer parent, 55 pairs, 11 components) is not
interpretable because the parent fails on the buggy version, so $S$ is undefined for it (the measured value, 0.83,
counts pre-existing failures). Mutation operators are logged per mutant but kills are not stored per oracle and
operator, so operator-level attribution is not possible from v1 data.

**Claim kept for the paper.** "On GO-D4J, mutation score is not a usable proxy for oracle validity: oracles that encode
the buggy output are as strong as, or stronger than, valid ones, because they sit on the faulty computation." No
generalisation beyond GO-D4J's construction.
