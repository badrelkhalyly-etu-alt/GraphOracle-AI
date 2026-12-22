import { useEffect, useState } from "react";

type Row = Record<string, string | number | boolean | null>;
type Corpus = { metrics: Row[]; superiority: Row[]; summary: Record<string, unknown> };
type Final = {
  generated_at: string; provenance: string; corpora: Record<string, Corpus>;
  policy_counts: Row[]; break_even: Row[]; cost_ci: Row[]; genuine: Row[]; genuine_invalid: Row[];
};
const f3 = (x: unknown) => (typeof x === "number" && isFinite(x) ? x.toFixed(3) : "–");
const NAMES: Record<string, string> = {
  PF: "Pass/fail filtering", "PF+R": "Pass/fail + review of failing", RR: "Review everything", COV: "Coverage filter",
  MUT: "Mutation filter", CV: "Concatenated verifier", LFV: "Late-fusion verifier", SEV: "Semantic-evidence verifier (recommended)",
  "RAC-SEV": "RAC-augmented verifier (not retained)", "RAC-SEV-Bayes(5,5)": "RAC-augmented, Bayes rule (5,5)",
  "SEV-Bayes(5,5)": "Semantic-evidence, Bayes rule (5,5)", B5_encoder_frozen_head: "UniXcoder + head (competitor)",
  B6_nli: "DeBERTa-v3 NLI (competitor)", B7_judge_qwen_small_cpu: "LLM judge Qwen2.5-Coder-1.5B (competitor)",
};
const name = (m: unknown) => NAMES[String(m)] ?? String(m);

export default function FinalEvaluation() {
  const [d, setD] = useState<Final | null>(null);
  const [err, setErr] = useState("");
  const [corpus, setCorpus] = useState("");
  const [slice, setSlice] = useState("all");
  const [cFA, setFA] = useState(5);
  const [cFR, setFR] = useState(5);
  const [pairA, setPairA] = useState("SEV");
  useEffect(() => {
    fetch("/demo/final_results.json").then((r) => (r.ok ? r.json() : Promise.reject(r.status)))
      .then((j: Final) => { setD(j); setCorpus(Object.keys(j.corpora).slice(-1)[0]); }).catch((e) => setErr(String(e)));
  }, []);
  if (err) return <p className="small">Final results not available ({err}). Run <span className="mono">python scripts/export_final_dashboard.py</span>.</p>;
  if (!d || !corpus) return <p className="small">Loading…</p>;
  const C = d.corpora[corpus];
  const S = C.summary as Record<string, unknown>;
  const n = Number(S.n) || 1;
  const slices = Array.from(new Set(C.metrics.map((r) => String(r.slice))));
  const rows = C.metrics.filter((r) => r.slice === slice);
  const Js = C.metrics.filter((r) => r.slice === "all")
    .map((p) => ({ m: String(p.method), J: (cFA * Number(p.FA) + cFR * Number(p.FR) + Number(p.HR)) / n }));
  const best = Math.min(...Js.map((x) => x.J));
  const As = Array.from(new Set(C.superiority.map((r) => String(r.A))));
  const sup = C.superiority.filter((r) => r.A === pairA);
  return (
    <>
      <h2>Final evaluation — confirmatory corpora</h2>
      <p className="lede">Frozen configurations and competitors, scored once with thresholds from the development corpus. Source: <span className="mono">{d.provenance}</span>; exported {d.generated_at}. Costs in the calculator are hypothetical.</p>
      <div className="card">
        <label className="small">Corpus <select value={corpus} onChange={(e) => { setCorpus(e.target.value); setSlice("all"); }}>{Object.keys(d.corpora).map((k) => <option key={k}>{k}</option>)}</select></label>{" "}
        <label className="small">Slice <select value={slice} onChange={(e) => setSlice(e.target.value)}>{slices.map((s) => <option key={s}>{s}</option>)}</select></label>
        <p className="small">{String(S.n)} oracles, {String(S.n_invalid)} invalid, {String(S.n_bug_revealing)} bug-revealing, {String(S.n_bugs)} bugs.</p>
        <table><thead><tr><th>method</th><th>FAR</th><th>FRR</th><th>review</th><th>bug-rev. kept</th><th>auto bug det.</th><th>FAR@0.40</th><th>AURC</th><th>MCC</th><th>ECE</th></tr></thead>
          <tbody>{rows.map((r) => <tr key={String(r.method)}><td>{name(r.method)}</td><td className="num">{f3(r.FAR)}</td><td className="num">{f3(r.FRR)}</td><td className="num">{f3(r.HRR)}</td><td className="num">{f3(r.bugrev_kept)}</td><td className="num">{f3(r.auto_bug_det)}</td><td className="num">{f3(r["FAR@0.40"])}</td><td className="num">{f3(r.AURC)}</td><td className="num">{f3(r.MCC)}</td><td className="num">{f3(r.ECE)}</td></tr>)}</tbody></table>
      </div>
      <div className="grid g2" style={{ marginTop: 16 }}>
        <div className="card"><h3>Cost per oracle (one review = 1)</h3>
          <label className="small">c_FA {cFA} <input type="range" min={0.5} max={50} step={0.5} value={cFA} onChange={(e) => setFA(+e.target.value)} /></label><br />
          <label className="small">c_FR {cFR} <input type="range" min={0.5} max={50} step={0.5} value={cFR} onChange={(e) => setFR(+e.target.value)} /></label>
          <table><thead><tr><th>method</th><th>J</th></tr></thead>
            <tbody>{Js.map((x) => <tr key={x.m} style={x.J === best ? { fontWeight: 700 } : {}}><td className="small">{name(x.m)}</td><td className="num">{x.J.toFixed(3)}</td></tr>)}</tbody></table>
        </div>
        <div className="card"><h3>Superiority matrix (pre-registered margins, Holm)</h3>
          <label className="small">Method A <select value={pairA} onChange={(e) => setPairA(e.target.value)}>{As.map((a) => <option key={a}>{a}</option>)}</select></label>
          <table><thead><tr><th>vs B</th><th>endpoint</th><th>Δ [95% CI]</th><th>Holm p</th><th>verdict</th></tr></thead>
            <tbody>{sup.map((r, i) => <tr key={i}><td className="small">{name(r.B)}</td><td className="mono small">{String(r.endpoint)}</td><td className="num">{f3(r.delta)} [{f3(r.lo)}; {f3(r.hi)}]</td><td className="num">{f3(r.p_holm)}</td><td className="small">{String(r.verdict)}</td></tr>)}</tbody></table>
        </div>
      </div>
      <div className="card" style={{ marginTop: 16 }}><h3>Genuine LLM-generated oracles (Commons Lang, Commons Math)</h3>
        <table><thead><tr><th>population</th><th>method</th><th>n</th><th>invalid not accepted</th><th>FR</th><th>review</th><th>bug-rev. kept</th></tr></thead>
          <tbody>{d.genuine.map((g, i) => <tr key={i}><td>{String(g.population)}</td><td>{String(g.method)}</td><td className="num">{String(g.n)}</td><td className="num">{String(g.invalid_not_accepted)}/{String(g.n_invalid)}</td><td className="num">{String(g.FR)}</td><td className="num">{f3(g.HRR)}</td><td className="num">{f3(g.bug_revealing_preserved)}</td></tr>)}</tbody></table>
        <p className="small">With one invalid oracle per population, false acceptance is not estimable.</p>
      </div>
    </>
  );
}
