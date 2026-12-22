# Statistical evidence report — GraphOracle-AI

All numbers are produced by the scripts named below from the stored raw predictions; none is typed by hand.
Method: paired cluster bootstrap over bugs (B = 2,000, seed 20261221), p = (1 + #extreme)/(B + 1), Holm correction
within the endpoint family of each pair, pre-registered margins (FAR, FRR 0.02; review 0.05; J 0.10; AURC 0.01;
MCC 0.05). "Superior" requires interval, Holm p < 0.05 and margin; otherwise "inconclusive" (never "equivalent").
Recommended configuration: semantic-evidence verifier (SEV).

## 1. Against test filtering (`campaign/experiments/exp_confirmatory_benchmark.py`)

| Population | Endpoint | SEV − pass/fail [95 % CI] | Holm p |
|---|---|---|---|
| Commons benchmark (CLI, CSV, Codec) | FAR | −0.169 [−0.275; −0.050] | 0.005 |
| | FRR | −0.430 [−0.559; −0.324] | 0.005 |
| | J (5,5) per oracle | −0.890 [−1.325; −0.507] | 0.005 |
| | MCC | +0.125 [0.043; 0.221] | 0.005 |
| | Review rate | +0.705 (inferior) | 0.005 |
| Unseen ecosystem (Gson, Jackson-Core, Compress) | FAR | −0.229 [−0.417; −0.024] | 0.028 |
| | FRR | −0.345 [−0.526; −0.222] | 0.005 |
| | J (5,5) | −0.844 [−1.588; −0.277] | 0.006 |
| | Review rate | +0.671 (inferior) | 0.005 |

Bug-revealing oracles kept: 52/52 and 51/51 (pass/fail: 0). Coverage and mutation filters coincide with pass/fail.

## 2. Against advanced competitors (Commons benchmark unless stated)

| Competitor | Significant advantages of SEV (Δ, Holm p) | Inconclusive / disadvantages |
|---|---|---|
| DeepSeek-Coder-6.7B judge | FAR@0.40 −0.191 [−0.294; −0.049] p=0.012; FAR −0.202 p=0.007; J −0.348 p=0.036; AURC −0.107 p=0.020; MCC +0.168 p=0.027 | review +0.200 (inferior, p=0.020); unseen ecosystem: all inconclusive (FAR@0.40 −0.229, p=0.17) |
| Qwen2.5-Coder-7B judge | review −0.295, J −0.224, AURC −0.354, MCC +0.224 (p≤0.044); unseen: review −0.329, J −0.242, AURC −0.482 (p=0.007) | FAR endpoints inconclusive |
| Granite-8B-Code judge | review −0.229, J −0.181, AURC −0.299, MCC +0.335 (p≤0.020); unseen: review −0.203 (p=0.007) | FAR endpoints inconclusive |
| Qwen2.5-Coder-1.5B judge | FRR −0.215, J −0.562, AURC −0.142, MCC +0.227 (p≤0.012) | review +0.248 (inferior); unseen: all inconclusive |
| UniXcoder + head | review −0.124 (p=0.021); unseen: review −0.229, J −0.316, AURC −0.276 (p=0.007) | FAR endpoints inconclusive |
| UniXcoder fine-tuned | review rate on the unseen ecosystem (−18.6 points, Holm p = 0.021) | all other endpoints inconclusive on both benchmarks (notebook 16, D42) |
| DeBERTa-v3 NLI | AURC −0.279, review −0.295, J −0.224, MCC +0.452 (p≤0.020); unseen: AURC, review, J (p≤0.010) | FAR endpoints inconclusive |

Full matrix: `campaign/SUPERIORITY_MATRIX.csv`, `campaign/results/BENCH-e5/`, `campaign/results/BENCH-e7/`.

## 3. Oracles written by open-weight LLMs (`campaign/experiments/exp_e6_confirmatory.py`)

| Population | Oracles / invalid / bug-revealing | Pass/fail FA, FR | SEV FA, FR, review | SEV vs pass/fail |
|---|---|---|---|---|
| CLI, CSV, Codec — new bugs | 103 / 84 / 0 | 0, 0 | 2, 0, 0.825 | review and J inferior (p ≤ 0.006); FAR inconclusive |
| CLI, CSV, Codec — bugs shared with Commons benchmark | 82 / 22 / 9 | 1, 9 | 5, 0, 0.378 | review inferior (p = 0.020); FAR, FRR inconclusive |
| Lang, Math (development side) | 208 / 51 / 9 | 4, 9 | 5, 0, 0.529 | review inferior |

152 of 157 invalid oracles fail on both versions; the five that pass on the buggy version are accepted by both pass/fail
and SEV; SEV's seven other false acceptances are failing oracles that it would report as bug findings.

## 4. Reproducibility of the GPU results

* Notebook 09 (T4), 10 (L4), 11 (A100): archives verified against their SHA-256 manifests; the genuine-oracle analysis
  recomputed locally is byte-identical to the Colab output; the Colab benchmark tables are recomputed locally from the
  raw predictions.
* Manuscript numbers: `campaign/experiments/verify_manuscript_numbers.py` regenerates the three result tables and checks
  the quoted figures (41/41 checks pass).
