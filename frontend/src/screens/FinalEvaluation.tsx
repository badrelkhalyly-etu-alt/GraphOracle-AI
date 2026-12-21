import { useEffect, useState } from "react";

type Row = Record<string, string | number | boolean | null>;
type Final = {
  generated_at: string; provenance: string; e5_methods: Row[]; paired: Row[]; status: Record<string, string>;
  policy_counts: Row[]; break_even: Row[]; cost_ci: Row[]; genuine: Row[]; genuine_invalid: Row[];
};
const f3 = (x: unknown) => (typeof x === "number" && isFinite(x) ? x.toFixed(3) : "–");
const NAMES: Record<string, string> = {
  PF: "Pass/fail filtering", COV: "Coverage-based", CV: "Concatenated verifier (original)", LFV: "Late-fusion verifier",
  SEV: "Semantic-evidence verifier", RR: "Retain & review all", "PF+R": "Pass/fail + review red",
};

export default function FinalEvaluation() {
  const [d, setD] = useState<Final | null>(null);
  const [err, setErr] = useState("");
  const [cFA, setFA] = useState(5);
  const [cFR, setFR] = useState(5);
  const [slice, setSlice] = useState("E5 all");
  useEffect(() => {
    fetch("/demo/final_results.json").then((r) => (r.ok ? r.json() : Promise.reject(r.status))).then(setD).catch((e) => setErr(String(e)));
  }, []);
  if (err) return <p className="small">Final results not available ({err}). Run <span className="mono">python scripts/export_final_dashboard.py</span>.</p>;
  if (!d) return <p className="small">Loading…</p>;
  const rows = d.e5_methods.filter((r) => r.slice === slice);
  const slices = Array.from(new Set(d.e5_methods.map((r) => String(r.slice))));
  const pols = d.policy_counts.map((p) => ({ name: String(p.policy), FA: Number(p.FA), FR: Number(p.FR), HR: Number(p.HR), J: cFA * Number(p.FA) + cFR * Number(p.FR) + Number(p.HR) }));
  const best = Math.min(...pols.map((p) => p.J));
  return (
    <>
      <h2>Final evaluation — confirmatory corpus E5</h2>
      <p className="lede">Frozen configurations scored once on Commons CLI, CSV and Codec (210 oracles, 89 invalid, 52 bug-revealing). Source: <span className="mono">{d.provenance}</span>, exported {d.generated_at}. Competitors appear only when their notebook run is recorded.</p>
      <div className="card"><h3>Methods</h3>
        <label className="small">Slice <select value={slice} onChange={(e) => setSlice(e.target.value)}>{slices.map((s) => <option key={s}>{s}</option>)}</select></label>
        <table><thead><tr><th>method</th><th>FAR</th><th>FRR</th><th>review</th><th>bug-rev. kept</th><th>auto bug det.</th><th>FAR@0.40</th><th>AURC</th><th>MCC</th></tr></thead>
          <tbody>{rows.map((r) => <tr key={String(r.method)}><td>{NAMES[String(r.method)] ?? String(r.method)}</td><td className="num">{f3(r.FAR)}</td><td className="num">{f3(r.FRR)}</td><td className="num">{f3(r.HRR)}</td><td className="num">{f3(r.bug_revealing_preserved)}</td><td className="num">{f3(r.auto_bug_detection)}</td><td className="num">{f3(r["FAR@0.40"])}</td><td className="num">{f3(r.AURC)}</td><td className="num">{f3(r.MCC)}</td></tr>)}</tbody></table>
      </div>
      <div className="grid g2" style={{ marginTop: 16 }}>
        <div className="card"><h3>Cost calculator (hypothetical costs, one review = 1)</h3>
          <p className="small">J = c_FA·FA + c_FR·FR + HR, computed from the measured counts of each policy.</p>
          <label className="small">c_FA {cFA} <input type="range" min={0.5} max={50} step={0.5} value={cFA} onChange={(e) => setFA(+e.target.value)} /></label><br />
          <label className="small">c_FR {cFR} <input type="range" min={0.5} max={50} step={0.5} value={cFR} onChange={(e) => setFR(+e.target.value)} /></label>
          <table><thead><tr><th>policy</th><th>FA</th><th>FR</th><th>HR</th><th>J</th></tr></thead>
            <tbody>{pols.map((p) => <tr key={p.name} style={p.J === best ? { fontWeight: 700 } : {}}><td className="mono small">{p.name}</td><td className="num">{String(p.FA)}</td><td className="num">{String(p.FR)}</td><td className="num">{String(p.HR)}</td><td className="num">{p.J.toFixed(1)}</td></tr>)}</tbody></table>
        </div>
        <div className="card"><h3>Break-even conditions</h3>
          <table><tbody>{d.break_even.map((b, i) => <tr key={i}><td className="mono small">{String(b.a)} cheaper than {String(b.b)}</td><td className="mono small">{String(b.condition_a_cheaper)}</td></tr>)}</tbody></table>
          <h3 style={{ marginTop: 12 }}>Competitor execution status</h3>
          <table><tbody>{Object.entries(d.status).filter(([k]) => k.startsWith("B")).map(([k, v]) => <tr key={k}><td className="mono small">{k}</td><td className="small">{v}</td></tr>)}</tbody></table>
        </div>
      </div>
      <div className="card" style={{ marginTop: 16 }}><h3>Genuine LLM-generated oracles (E3 Lang, E3b Math)</h3>
        <table><thead><tr><th>population</th><th>method</th><th>n</th><th>invalid caught</th><th>FR</th><th>review</th><th>bug-rev. kept</th></tr></thead>
          <tbody>{d.genuine.map((g, i) => <tr key={i}><td>{String(g.population)}</td><td>{String(g.method)}</td><td className="num">{String(g.n)}</td><td className="num">{String(g.invalid_not_accepted)}/{String(g.n_invalid)}</td><td className="num">{String(g.FR)}</td><td className="num">{f3(g.HRR)}</td><td className="num">{f3(g.bug_revealing_preserved)}</td></tr>)}</tbody></table>
        <p className="small">With one invalid oracle per population, false acceptance is not estimable.</p>
      </div>
    </>
  );
}
