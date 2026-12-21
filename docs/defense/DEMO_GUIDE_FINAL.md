# Doctoral defense — demonstration guide (15 minutes)

**Setup (before the session).** `docker compose up --build` (platform on http://localhost:5173), or with no backend:
`cd frontend && npm run dev` (demo mode reads `frontend/public/demo/`). Keep `paper/GraphOracle-AI_IEEEAccess.pdf` open.

| Min | Screen / artefact | What to show | Message |
|---|---|---|---|
| 0–2 | Research dashboard | GO-D4J, populations | Oracles labelled by differential execution; fixed version never a feature |
| 2–5 | Bugs → Lang-14 → Interactive CFG, Traceability graph | worked example (paper, Section IV) | A correct oracle fails on buggy code; pass/fail would delete it |
| 5–7 | Oracle verification, Typed decisions | p, γ, verdict vs action | Verdict separated from action: HUMAN_REVIEW, not REJECT |
| 7–11 | **Final evaluation (E5)** | methods table; cost calculator: move c_FA/c_FR sliders | Advantage over pass/fail is conditional: 15c_FA+52c_FR>148c_HR; set (2,1) to show pass/fail winning |
| 11–13 | Final evaluation → genuine LLM oracles | 1 invalid per population | Honest scope: genuine invalid detection not established; bug-revealing preservation is |
| 13–15 | Paper RQ1 + `campaign/` | F1 CFG twins, F2 mutation, F3 threshold transfer; pre-registrations, tags | Negative findings drove the design; protocol frozen before data |

**Likely questions.** *Why not an LLM judge?* Protocol and code are frozen (B7); not executed for lack of Hub/GPU access — no claim made.
*Is the graph useful?* Not for accuracy (F1); assertion-level SOEG explains decisions. *Costs?* Hypothetical; the paper gives
break-even lines a team can check against its own costs. *Why so much review?* Abstention is the price of not accepting
wrong oracles; the budget figure shows the trade-off at equal review.
