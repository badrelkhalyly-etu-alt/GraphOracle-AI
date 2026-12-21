import FinalEvaluation from "./screens/FinalEvaluation";
import { useCallback, useEffect, useMemo, useState } from "react";
import cytoscape from "cytoscape";
import { useRef } from "react";
import { api, isDemo } from "./api";
import type { BugRow, Instance, MethodRow, Summary, Verification } from "./types";
import CfgView, { exportCfg, toGraphML } from "./components/CfgView";
import Code from "./components/Code";
import { Confusion, HBar, Reliability, RiskCoverage, colorOf } from "./components/Charts";

const SCREENS = [
  ["Research", [["dash", "Research dashboard"], ["bugs", "Projects & bugs"]]],
  ["Evidence", [["code", "Java code viewer"], ["req", "Requirements viewer"], ["tests", "Test & oracle viewer"], ["cfg", "Interactive CFG"], ["trace", "Traceability graph"]]],
  ["Decision", [["verify", "Oracle verification"], ["typed", "Typed decisions"], ["exec", "Execution & coverage"]]],
  ["Evaluation", [["final", "Final evaluation (E5)"], ["compare", "Comparative experiments"], ["confusion", "Confusion & metrics"], ["history", "Experiment history"], ["export", "Report export"]]],
] as const;

const f3 = (x: unknown) => (typeof x === "number" && isFinite(x) ? x.toFixed(3) : "–");
const pct = (x: unknown) => (typeof x === "number" && isFinite(x) ? (100 * x).toFixed(1) + "%" : "–");
const Pill = ({ v }: { v: string }) => <span className={`pill ${v}`}>{v}</span>;

type Ev = { doc_examples: [string, string, string][]; doc_status: number; graph: Record<string, number> };
type Inst = Instance & { evidence_summary?: Ev };

export default function App() {
  const [screen, setScreen] = useState("dash");
  const [summary, setSummary] = useState<Summary | null>(null);
  const [bugs, setBugs] = useState<BugRow[]>([]);
  const [bugId, setBugId] = useState<string>("");
  const [insts, setInsts] = useState<Inst[]>([]);
  const [instId, setInstId] = useState<string>("");
  const [evalMode, setEvalMode] = useState(false);
  const [err, setErr] = useState<string>("");

  useEffect(() => {
    api.summary().then(setSummary).catch((e) => setErr(String(e)));
    api.bugs().then((b) => {
      setBugs(b);
      const start = new URLSearchParams(location.search).get("bug") || b.find((x) => x.status === "ok" && (x.n_instances ?? 0) > 5)?.project + "-" + b.find((x) => x.status === "ok" && (x.n_instances ?? 0) > 5)?.bug;
      if (start) setBugId(start);
    }).catch((e) => setErr(String(e)));
  }, []);
  useEffect(() => {
    if (!bugId) return;
    api.bug(bugId).then((d) => { setInsts(d.instances as Inst[]); setInstId(d.instances[0]?.instance_id ?? ""); }).catch((e) => setErr(String(e)));
  }, [bugId]);
  const inst = useMemo(() => insts.find((i) => i.instance_id === instId) ?? insts[0], [insts, instId]);
  const goto = useCallback((iid: string) => {
    const b = iid.split(":")[0];
    setBugId(b);
    setTimeout(() => setInstId(iid), 300);
    setScreen("verify");
  }, []);

  const ctx = { summary, bugs, bugId, setBugId, insts, inst, setInstId, evalMode, goto, setScreen };
  return (
    <div className="shell">
      <nav className="side">
        <h1>GraphOracle-AI</h1>
        <div className="sub">Graph-guided probabilistic oracle verification</div>
        {SCREENS.map(([g, items], gi) => (
          <div key={g}>
            <div className="grp">{g}</div>
            {items.map(([id, label], i) => {
              const n = SCREENS.slice(0, gi).reduce((a, s) => a + s[1].length, 0) + i + 1;
              return <button key={id} className={screen === id ? "on" : ""} onClick={() => setScreen(id)}><span className="n">{String(n).padStart(2, "0")}</span>{label}</button>;
            })}
          </div>
        ))}
        <div className="grp">Context</div>
        <div style={{ padding: "0 6px" }}>
          <select value={bugId} onChange={(e) => setBugId(e.target.value)} style={{ width: "100%" }}>
            {bugs.filter((b) => b.status === "ok" && (b.n_instances ?? 0) > 0).map((b) => <option key={b.project + b.bug} value={`${b.project}-${b.bug}`}>{b.project}-{b.bug} ({b.n_instances})</option>)}
          </select>
          <label className="small" style={{ display: "block", marginTop: 10 }}>
            <input type="checkbox" checked={evalMode} onChange={(e) => setEvalMode(e.target.checked)} /> show ground truth (evaluation view)
          </label>
          <p className="small muted">Ground truth (differential execution on the fixed version) is never sent to the verifier.</p>
        </div>
      </nav>
      <main>
        {isDemo() && <div className="banner"><b>Demonstration mode.</b> No backend reachable: screens show an offline snapshot of stored experiment outputs ({summary?.provenance.source ?? "results/"}, generated {summary?.provenance.generated_at ?? "?"}). Verification outputs come from held-out fold models. Live CFG extraction and verification need <span className="mono">docker compose up</span>.</div>}
        {err && <div className="banner">Error: {err}</div>}
        {screen === "dash" && <Dashboard {...ctx} />}
        {screen === "bugs" && <Bugs {...ctx} />}
        {screen === "code" && inst && <CodeScreen inst={inst} />}
        {screen === "req" && inst && <ReqScreen inst={inst} />}
        {screen === "tests" && <TestsScreen {...ctx} />}
        {screen === "cfg" && inst && <CfgScreen inst={inst} />}
        {screen === "trace" && inst && <TraceScreen inst={inst} />}
        {screen === "verify" && inst && <VerifyScreen inst={inst} evalMode={evalMode} insts={insts} setInstId={setInstId} />}
        {screen === "typed" && inst && <TypedScreen v={inst.verification} />}
        {screen === "exec" && <ExecScreen insts={insts} evalMode={evalMode} />}
        {screen === "final" && <FinalEvaluation />}
        {screen === "compare" && summary && <CompareScreen summary={summary} />}
        {screen === "confusion" && summary && <ConfusionScreen summary={summary} />}
        {screen === "history" && <HistoryScreen />}
        {screen === "export" && summary && <ExportScreen summary={summary} />}
      </main>
    </div>
  );
}

type Ctx = {
  summary: Summary | null; bugs: BugRow[]; bugId: string; setBugId: (s: string) => void; insts: Inst[]; inst?: Inst;
  setInstId: (s: string) => void; evalMode: boolean; goto: (iid: string) => void; setScreen: (s: string) => void;
};

function methodRow(s: Summary, m: string): MethodRow | undefined { return s.methods.find((x) => x.method === m); }

function Dashboard({ summary, goto }: Ctx) {
  if (!summary) return <p>Loading stored results…</p>;
  const b7 = methodRow(summary, "B7_full"), b1 = methodRow(summary, "B1_passfail");
  const ci = summary.ci["B7_full"] ?? {};
  const d = summary.dataset as Record<string, number>;
  const ex = summary.defense_examples;
  return (
    <>
      <h2>Research dashboard</h2>
      <p className="lede">Does a passing test protect a defect? GraphOracle-AI judges each test assertion against requirement evidence, the control-flow graph of the method under test and execution evidence, and returns a calibrated, typed decision — or abstains. Values below are means over the repetitions of bug-component-grouped cross-validation ({summary.provenance.protocol}).</p>
      <div className="grid g4">
        <div className="card kpi"><div className="l">oracles · bugs</div><div className="v">{d.n_instances} · {d.n_bugs_included}</div><div className="ci">{d.n_valid} valid / {d.n_invalid} invalid · {d.n_components} independent groups</div></div>
        <div className="card kpi"><div className="l">B7 macro-F1 (decided)</div><div className="v">{f3(b7?.macro_f1)}</div><div className="ci">95% CI {f3(ci.macro_f1_lo)}–{f3(ci.macro_f1_hi)}</div></div>
        <div className="card kpi"><div className="l">false acceptance (B7 vs pass/fail)</div><div className="v">{pct(b7?.false_acceptance_rate)}</div><div className="ci">pass/fail filtering: {pct(b1?.false_acceptance_rate)}</div></div>
        <div className="card kpi"><div className="l">decided automatically</div><div className="v">{pct(b7?.decision_coverage)}</div><div className="ci">human review rate {pct(b7?.human_review_rate)}</div></div>
      </div>
      <h3>Defense walkthrough</h3>
      <div className="grid g3">
        <div className="card story"><h4>A green test can be wrong</h4><p className="small">An oracle derived from the implementation's own output passes on the defective code — it protects the bug. Pass/fail filtering accepts it; GraphOracle-AI cannot prove it wrong but refuses to accept it blindly and sends it to review.</p>{ex.green_wrong && <button className="b" onClick={() => goto(ex.green_wrong)}>Open example →</button>}</div>
        <div className="card story"><h4>A red test can be right</h4><p className="small">A legitimate oracle fails because the code is defective. It must become a BUG_FINDING, never be "repaired" to match the code.</p>{ex.red_right && <button className="b" onClick={() => goto(ex.red_right)}>Open example →</button>}</div>
        <div className="card story"><h4>Uncertainty goes to a human</h4><p className="small">When calibrated confidence is below the frozen threshold τ, the verifier abstains (UNKNOWN → HUMAN_REVIEW) instead of guessing.</p>{ex.uncertain && <button className="b" onClick={() => goto(ex.uncertain)}>Open example →</button>}</div>
      </div>
      <h3>Headline comparison</h3>
      <MethodsTable summary={summary} only={["B1_passfail", "B2_coverage", "B3_mutation", "B4_rules", "B5_text", "B6_graph", "B7_full"]} />
    </>
  );
}

function MethodsTable({ summary, only }: { summary: Summary; only?: string[] }) {
  const rows = summary.methods.filter((m) => !only || only.includes(m.method));
  return (
    <table>
      <thead><tr><th>method</th><th>coverage</th><th>sel. risk</th><th>macro-F1</th><th>eff. acc.</th><th>FAR</th><th>FRR</th><th>bug detection</th><th>Brier</th><th>ECE</th><th>AURC</th></tr></thead>
      <tbody>
        {rows.map((m) => (
          <tr key={m.method} className={m.method === "B7_full" ? "sel" : ""}>
            <td className="mono">{m.method}</td><td className="num">{f3(m.decision_coverage)}</td><td className="num">{f3(m.selective_risk)}</td>
            <td className="num">{f3(m.macro_f1)}</td><td className="num">{f3(m.accuracy_effective)}</td><td className="num">{f3(m.false_acceptance_rate)}</td>
            <td className="num">{f3(m.false_rejection_rate)}</td><td className="num">{f3(m.bug_detection_rate)}</td><td className="num">{f3(m.brier)}</td><td className="num">{f3(m.ece)}</td><td className="num">{f3(m.aurc)}</td>
          </tr>
        ))}
      </tbody>
    </table>
  );
}

function Bugs({ bugs, setBugId, setScreen }: Ctx) {
  const ok = bugs.filter((b) => b.status === "ok");
  return (
    <>
      <h2>Projects & bugs</h2>
      <p className="lede">Every considered Defects4J bug is listed, including exclusions and their reason (negative results are preserved). A bug is included only if its developer trigger tests fail on the buggy and pass on the fixed version in two repeated runs.</p>
      <p className="mono small">{ok.length} included / {bugs.length} considered</p>
      <table>
        <thead><tr><th>bug</th><th>status</th><th>oracles</th><th>issue</th><th>buggy rev</th><th>fixed rev</th><th>reason (if excluded)</th></tr></thead>
        <tbody>
          {bugs.map((b) => (
            <tr key={b.project + b.bug} className={b.status === "ok" && b.n_instances ? "click" : ""} onClick={() => { if (b.status === "ok" && b.n_instances) { setBugId(`${b.project}-${b.bug}`); setScreen("tests"); } }}>
              <td className="mono">{b.project}-{b.bug}</td><td><span className={`pill ${b.status === "ok" ? "VALID" : "UNKNOWN"}`}>{b.status}</span></td>
              <td className="num">{b.n_instances ?? 0}</td><td>{b.report_url ? <a href={b.report_url} target="_blank" rel="noreferrer">{b.report_id}</a> : "–"}</td>
              <td className="mono small">{b.revision_buggy?.slice(0, 8)}</td><td className="mono small">{b.revision_fixed?.slice(0, 8)}</td><td className="small">{b.reason}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </>
  );
}

function CodeScreen({ inst }: { inst: Inst }) {
  return (
    <>
      <h2>Java code viewer</h2>
      <p className="lede">Focal method <span className="mono">{inst.focal.signature}</span> in <span className="mono">{inst.focal.file}</span> — the implementation under test (buggy revision). Line shading is JaCoCo coverage produced by the test method <span className="mono">{inst.test_method}</span>. Resolution: {inst.focal.resolution}.</p>
      <Code source={inst.method_source} firstLine={inst.focal.start_line} coverage={inst.coverage} />
    </>
  );
}

function ReqScreen({ inst }: { inst: Inst }) {
  const ev = inst.evidence_summary;
  return (
    <>
      <h2>Requirements viewer</h2>
      <p className="lede">Trusted requirement evidence R: the Javadoc contract of the focal method as it exists in the version under test (no future versions, no issue text written after the fix).</p>
      <div className="grid g2">
        <div className="card"><h3>Javadoc of {inst.focal.method}</h3><pre className="mono small" style={{ whiteSpace: "pre-wrap" }}>{inst.requirement || "(no Javadoc — requirement evidence missing)"}</pre></div>
        <div className="card">
          <h3>Executable examples parsed from R</h3>
          {ev?.doc_examples.length ? (
            <table><thead><tr><th>method</th><th>arguments</th><th>documented result</th></tr></thead>
              <tbody>{ev.doc_examples.slice(0, 40).map((e, i) => <tr key={i}><td className="mono">{e[0]}</td><td className="mono">{e[1]}</td><td className="mono">{e[2]}</td></tr>)}</tbody></table>
          ) : <p className="muted">No executable examples in this Javadoc.</p>}
          <h3>Alignment with the selected assertion</h3>
          <p className="mono small">{inst.assert_text}</p>
          <p>Requirement alignment: {ev?.doc_status === 1 ? <Pill v="VALID" /> : ev?.doc_status === -1 ? <Pill v="INVALID" /> : <span className="pill UNKNOWN">NO DOCUMENTED EXAMPLE</span>}</p>
        </div>
      </div>
    </>
  );
}

function TestsScreen({ insts, setInstId, evalMode, setScreen, inst }: Ctx) {
  return (
    <>
      <h2>Test & oracle viewer</h2>
      <p className="lede">Candidate oracles of the trigger tests. Each assertion is executed as an independent soft assertion on the implementation under test. {evalMode ? "Evaluation view: provenance of each oracle and its differential outcome (buggy→fixed) are shown." : "Enable the evaluation view to see the ground truth."}</p>
      <table>
        <thead><tr><th>test method</th><th>assertion</th><th>on code under test</th>{evalMode && <><th>origin</th><th>buggy→fixed</th><th>truth</th></>}<th>decision</th></tr></thead>
        <tbody>
          {insts.map((i) => (
            <tr key={i.instance_id} className={`click ${inst?.instance_id === i.instance_id ? "sel" : ""}`} onClick={() => { setInstId(i.instance_id); setScreen("verify"); }}>
              <td className="mono small">{i.test_method}</td><td className="mono small">{i.assert_text}</td><td><Pill v={i.exec_buggy} /></td>
              {evalMode && <><td className="tag">{i.variant}</td><td className="mono">{i.label_cell}</td><td><Pill v={i.label} /></td></>}
              <td>{i.verification ? <Pill v={i.verification.action.choice} /> : "–"}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </>
  );
}

function CfgScreen({ inst }: { inst: Inst }) {
  const [line, setLine] = useState<number | null>(null);
  const m = inst.cfg.metrics;
  const g = inst.evidence_summary?.graph ?? {};
  return (
    <>
      <h2>Interactive control-flow graph</h2>
      <p className="lede">Statement-level CFG of <span className="mono">{inst.cfg.method}</span> extracted with tree-sitter-java, overlaid with the coverage of the test on the code under test. The graph features below are inputs of the verifier (their contribution is measured by ablation A1). Click a node to locate it in the source.</p>
      <div className="row" style={{ marginBottom: 8 }}>
        <button className="b" onClick={() => exportCfg(inst.cfg)}>Export JSON</button>
        <button className="b" onClick={() => toGraphML(inst.cfg)}>Export GraphML</button>
        <span className="mono small">nodes {m.n_nodes} · edges {m.n_edges} · cyclomatic {m.cyclomatic_decisions} · predicates {m.n_predicates} · loops {m.n_loops} · exception edges {m.n_exc_edges}</span>
      </div>
      <div className="grid g2" style={{ gridTemplateColumns: "3fr 2fr" }}>
        <CfgView cfg={inst.cfg} coverage={inst.coverage} onSelect={setLine} />
        <div>
          <div className="card">
            <h3>Graph evidence used by the verifier</h3>
            <table><tbody>{Object.entries(g).map(([k, v]) => <tr key={k}><td className="mono small">{k}</td><td className="num">{f3(v)}</td></tr>)}</tbody></table>
          </div>
          <div style={{ marginTop: 12 }}><Code source={inst.method_source} firstLine={inst.focal.start_line} coverage={inst.coverage} highlight={line} /></div>
        </div>
      </div>
    </>
  );
}

function TraceScreen({ inst }: { inst: Inst }) {
  const ref = useRef<HTMLDivElement>(null);
  const covered = inst.cfg.nodes.filter((n) => (inst.coverage[String(n.start_line)]?.[1] ?? 0) > 0).length;
  const v = inst.verification;
  useEffect(() => {
    if (!ref.current) return;
    const nodes = [
      ["R", `Requirement\nJavadoc ${inst.focal.method} (${inst.evidence_summary?.doc_examples.length ?? 0} examples)`, "#24527a"],
      ["A", `Assertion\n${inst.assert_text.slice(0, 60)}`, "#1b2330"],
      ["M", `Method\n${inst.focal.signature.slice(0, 60)}`, "#4a5566"],
      ["G", `CFG region\n${covered}/${inst.cfg.nodes.length} nodes executed`, "#1f7a63"],
      ["E", `Execution evidence\noutcome on code under test: ${inst.exec_buggy}`, "#a77b12"],
      ["D", `Decision\n${v ? v.verdict.choice + " → " + v.action.choice : "–"}`, "#6a3fa0"],
    ];
    const edges = [["R", "A", "specifies"], ["A", "M", "observes"], ["M", "G", "has CFG"], ["G", "E", "covered by test"], ["E", "D", "evidence"], ["R", "D", "evidence"], ["G", "D", "evidence"], ["A", "D", "judged"]];
    const cy = cytoscape({
      container: ref.current,
      elements: [...nodes.map(([id, label, c]) => ({ data: { id, label, c } })), ...edges.map(([s, t, l], i) => ({ data: { id: "e" + i, source: s, target: t, l } }))],
      layout: { name: "breadthfirst", directed: true, roots: ["R"], spacingFactor: 1.1 } as cytoscape.LayoutOptions,
      style: [
        { selector: "node", style: { label: "data(label)", "text-wrap": "wrap", "text-max-width": "220px", "font-family": "IBM Plex Mono", "font-size": 10, "text-valign": "center", shape: "round-rectangle", width: 240, height: 50, "background-color": "#fffdf8", "border-width": 2, "border-color": "data(c)" } },
        { selector: "edge", style: { label: "data(l)", "font-size": 9, "curve-style": "bezier", "target-arrow-shape": "triangle", "line-color": "#8a93a1", "target-arrow-color": "#8a93a1", "text-background-color": "#f6f4ee", "text-background-opacity": 1 } },
      ],
    });
    return () => cy.destroy();
  }, [inst, covered, v]);
  return (
    <>
      <h2>Assertion–requirement traceability</h2>
      <p className="lede">The Test Evidence Graph links Requirement → Assertion → Method → CFG region → Execution evidence → Decision for the selected oracle.</p>
      <div ref={ref} className="cy" style={{ height: 520 }} />
    </>
  );
}

function VerifyScreen({ inst, evalMode, insts, setInstId }: { inst: Inst; evalMode: boolean; insts: Inst[]; setInstId: (s: string) => void }) {
  const [live, setLive] = useState<Verification | null>(null);
  const [msg, setMsg] = useState("");
  useEffect(() => { setLive(null); setMsg(""); }, [inst]);
  const v = live ?? inst.verification;
  return (
    <>
      <h2>Oracle verification panel</h2>
      <div className="row" style={{ marginBottom: 10 }}>
        <select value={inst.instance_id} onChange={(e) => setInstId(e.target.value)} style={{ maxWidth: 680 }}>
          {insts.map((i) => <option key={i.instance_id} value={i.instance_id}>{i.test_method} · {i.assert_text.slice(0, 80)}</option>)}
        </select>
        <button className="b primary" onClick={() => api.verifyLive(inst).then(setLive).catch((e) => setMsg(String(e.message ?? e)))}>Run live verification</button>
      </div>
      {msg && <div className="banner">{msg}</div>}
      <div className="grid g2">
        <div className="card">
          <h3>Assertion A</h3><p className="mono">{inst.assert_text}</p>
          <p className="small">Outcome on the implementation under test: <Pill v={inst.exec_buggy} /> {inst.exec_buggy === "P" ? "passes (green)" : "fails (red)"}</p>
          <h3>Evidence</h3>
          <table><tbody>
            <tr><td>requirement</td><td>{inst.evidence_summary?.doc_status === 1 ? "documented example agrees" : inst.evidence_summary?.doc_status === -1 ? "documented example contradicts" : "no matching example"}</td></tr>
            <tr><td>CFG</td><td className="mono small">{inst.cfg.metrics.n_nodes} nodes, cyclomatic {inst.cfg.metrics.cyclomatic_decisions}, node coverage {pct(inst.evidence_summary?.graph.c_node_cov)}</td></tr>
            <tr><td>execution</td><td className="mono small">{inst.exec_buggy} · mutation score {f3(inst.mutation_score ?? NaN)} ({inst.n_mutants ?? 0} mutants)</td></tr>
          </tbody></table>
          {evalMode && <p className="small">Ground truth: <Pill v={inst.label} /> (buggy→fixed {inst.label_cell}, origin <span className="tag">{inst.variant}</span>)</p>}
        </div>
        <div className="card">
          {v ? <DecisionCard v={v} /> : <p className="muted">No stored verification for this oracle.</p>}
        </div>
      </div>
    </>
  );
}

function DecisionCard({ v }: { v: Verification }) {
  const p = v.scores.find((s) => s.name === "oracle_validity")?.value ?? 0;
  const conf = Math.max(p, 1 - p);
  return (
    <>
      <h3>Decision · {v.source ?? "stored held-out output"}</h3>
      <div className="row"><span>verdict</span><Pill v={v.verdict.choice} /><span>action</span><Pill v={v.action.choice} /></div>
      <p className="small">{v.action.evidence.join(" · ")}</p>
      <div style={{ position: "relative", margin: "18px 0 6px" }}>
        <div className="bar" style={{ height: 14 }}><div style={{ width: `${p * 100}%`, background: "#1f7a63" }} /></div>
        <div style={{ position: "absolute", left: `${v.threshold * 100}%`, top: -6, height: 26, borderLeft: "2px dashed #a77b12" }} />
        <div style={{ position: "absolute", left: `${(1 - v.threshold) * 100}%`, top: -6, height: 26, borderLeft: "2px dashed #a77b12" }} />
      </div>
      <p className="mono small">P(valid)={f3(p)} · confidence={f3(conf)} · frozen τ={f3(v.threshold)} → {conf >= v.threshold ? "decide" : "abstain"}</p>
    </>
  );
}

function TypedScreen({ v }: { v?: Verification }) {
  if (!v) return <p>No verification output for this oracle.</p>;
  const maxAbs = Math.max(1e-6, ...v.explanation.map((e) => Math.abs(e[1])));
  return (
    <>
      <h2>Typed decision output</h2>
      <p className="lede">Boolean, Choice and Score primitives. Scores marked <span className="tag">heuristic_score</span> are not probabilities; only <span className="tag">calibrated_probability</span> values are calibrated (Platt scaling on the validation partition).</p>
      <div className="grid g2">
        <div className="card"><h3>Boolean decisions</h3>
          <table><tbody>{v.booleans.map((b) => <tr key={b.question}><td>{b.question}</td><td><span className={`pill ${b.value ? "VALID" : "INVALID"}`}>{String(b.value)}</span></td><td className="num">{b.probability == null ? "–" : f3(b.probability)}</td><td className="tag">{b.kind}</td></tr>)}</tbody></table>
          <h3>Choice decisions</h3>
          <p>{v.verdict.question}: <Pill v={v.verdict.choice} /> · {v.action.question}: <Pill v={v.action.choice} /></p>
        </div>
        <div className="card"><h3>Score decisions</h3>
          <table><tbody>{v.scores.map((s) => <tr key={s.name}><td className="mono small">{s.name}</td><td style={{ width: 160 }}><HBar value={s.value} /></td><td className="num">{f3(s.value)}</td><td className="tag">{s.kind}</td></tr>)}</tbody></table>
        </div>
      </div>
      <h3>Why? Contributions to the logit (coefficient × feature)</h3>
      <div className="card">
        {v.explanation.map(([n, c]) => (
          <div key={n} className="row" style={{ marginBottom: 4 }}>
            <span className="mono small" style={{ width: 260 }}>{n}</span>
            <div style={{ width: 300, display: "flex" }}>
              <div style={{ width: 150, display: "flex", justifyContent: "flex-end" }}>{c < 0 && <div style={{ width: `${(-c / maxAbs) * 150}px`, height: 10, background: "#b4432f" }} />}</div>
              <div style={{ width: 150 }}>{c > 0 && <div style={{ width: `${(c / maxAbs) * 150}px`, height: 10, background: "#1f7a63" }} />}</div>
            </div>
            <span className="mono small">{c > 0 ? "+" : ""}{c.toFixed(3)} {c > 0 ? "→ valid" : "→ invalid"}</span>
          </div>
        ))}
      </div>
      <p className="small muted">Model {v.model_version}, provider {v.provider}, latency {f3(v.latency_ms)} ms.</p>
    </>
  );
}

function ExecScreen({ insts, evalMode }: { insts: Inst[]; evalMode: boolean }) {
  return (
    <>
      <h2>Execution & coverage reports</h2>
      <p className="lede">Execution evidence on the implementation under test: oracle outcome (2 identical runs required), JaCoCo coverage of the focal method by the test method, and the B3 mutation score (operators ROR/COR/AOR/NEG/CRP on the focal method).</p>
      <table>
        <thead><tr><th>oracle</th><th>outcome</th><th>node cov.</th><th>pred. cov.</th><th>partial preds</th><th>mutation score</th>{evalMode && <th>outcome on fixed</th>}</tr></thead>
        <tbody>{insts.map((i) => (
          <tr key={i.instance_id}><td className="mono small">{i.assert_text.slice(0, 90)}</td><td><Pill v={i.exec_buggy} /></td>
            <td className="num">{pct(i.evidence_summary?.graph.c_node_cov)}</td><td className="num">{pct(i.evidence_summary?.graph.c_pred_cov)}</td><td className="num">{pct(i.evidence_summary?.graph.c_pred_partial)}</td>
            <td className="num">{f3(i.mutation_score ?? NaN)}</td>{evalMode && <td><Pill v={i.label_cell[1]} /></td>}</tr>
        ))}</tbody>
      </table>
    </>
  );
}

function CompareScreen({ summary }: { summary: Summary }) {
  const prob = ["B7_full", "B5_text", "B6_graph", "A1_noCFG", "A2_noReq", "A3_noExec", "X_execOnly"];
  const [sel, setSel] = useState<string[]>(["B7_full", "B5_text", "B6_graph", "A1_noCFG", "X_execOnly"]);
  return (
    <>
      <h2>Comparative experiment dashboard</h2>
      <p className="lede">Same instances, same folds for every method. Operational filters (B1–B3) and rules (B4) decide everything or abstain by construction; probabilistic verifiers are compared at matched coverage through risk–coverage curves.</p>
      <MethodsTable summary={summary} />
      <div className="grid g2" style={{ marginTop: 16 }}>
        <div className="card"><h3>Risk–coverage (out-of-fold, repetition 0)</h3><RiskCoverage data={summary.risk_coverage} methods={sel} />
          <div className="legend">{prob.map((m) => <label key={m}><input type="checkbox" checked={sel.includes(m)} onChange={(e) => setSel(e.target.checked ? [...sel, m] : sel.filter((x) => x !== m))} /><i style={{ background: colorOf(m) }} />{m}</label>)}</div>
        </div>
        <div className="card"><h3>Paired comparisons (B7 vs …)</h3>
          <table><thead><tr><th>comparison</th><th>Δ eff. acc.</th><th>Wilcoxon p</th><th>McNemar p</th></tr></thead>
            <tbody>{summary.paired.map((r) => <tr key={String(r.comparison)}><td className="mono small">{String(r.comparison)}</td><td className="num">{f3(r.mean_component_diff_eff_acc)}</td><td className="num">{f3(r.wilcoxon_p)}</td><td className="num">{f3(r.mcnemar_exact_p)}</td></tr>)}</tbody></table>
        </div>
      </div>
      {summary.external && <><h3>External validation (project held out)</h3><p className="small">{summary.external.note}</p><MethodsTable summary={{ ...summary, methods: summary.external.methods }} /></>}
    </>
  );
}

function ConfusionScreen({ summary }: { summary: Summary }) {
  const [m, setM] = useState("B7_full");
  const row = methodRow(summary, m);
  const rel = summary.reliability[m];
  return (
    <>
      <h2>Confusion matrix & evaluation metrics</h2>
      <div className="row"><select value={m} onChange={(e) => setM(e.target.value)}>{summary.methods.map((x) => <option key={x.method}>{x.method}</option>)}</select><span className="small muted">mean counts per repetition</span></div>
      {row && <div className="grid g2" style={{ marginTop: 12 }}>
        <div className="card"><h3>Confusion (rows: ground truth)</h3><Confusion m={row} />
          <h3>Metrics</h3>
          <table><tbody>{["accuracy_decided", "accuracy_effective", "macro_f1", "precision_valid", "recall_valid", "precision_invalid", "recall_invalid", "false_acceptance_rate", "false_rejection_rate", "decision_coverage", "human_review_rate", "selective_risk", "brier", "ece", "aurc", "risk_at_cov80", "risk_at_cov90", "bug_detection_rate"].map((k) => <tr key={k}><td className="mono small">{k}</td><td className="num">{f3(row[k])}</td></tr>)}</tbody></table>
        </div>
        <div className="card"><h3>Reliability diagram</h3>{rel ? <Reliability data={rel} /> : <p className="muted">Deterministic method: no probabilities.</p>}</div>
      </div>}
    </>
  );
}

function HistoryScreen() {
  const [h, setH] = useState<{ verifications: Record<string, unknown>[]; runs: Record<string, unknown>[] } | null>(null);
  useEffect(() => { api.history().then(setH); }, []);
  if (!h) return (<><h2>Experiment history</h2><p className="lede">Experiment runs and every live verification are recorded in PostgreSQL with provenance (model version, threshold, source). History needs the backend; it is not available in demonstration mode.</p></>);
  return (
    <>
      <h2>Experiment history</h2>
      <h3>Experiment runs</h3>
      <table><thead><tr><th>id</th><th>name</th><th>protocol</th><th>commit</th><th>finished</th><th>methods</th></tr></thead>
        <tbody>{h.runs.map((r) => <tr key={String(r.id)}><td>{String(r.id)}</td><td>{String(r.name)}</td><td>{String(r.protocol)}</td><td className="mono small">{String(r.git_commit ?? "").slice(0, 8)}</td><td>{String(r.finished_at)}</td><td>{String(r.n_methods)}</td></tr>)}</tbody></table>
      <h3>Verifications</h3>
      <table><thead><tr><th>id</th><th>instance</th><th>verdict</th><th>action</th><th>P(valid)</th><th>model</th><th>when</th></tr></thead>
        <tbody>{h.verifications.map((r) => <tr key={String(r.id)}><td>{String(r.id)}</td><td className="mono small">{String(r.instance_id)}</td><td><Pill v={String(r.verdict)} /></td><td><Pill v={String(r.action)} /></td><td className="num">{f3(r.p_valid)}</td><td className="mono small">{String(r.model_version)}</td><td className="small">{String(r.created_at)}</td></tr>)}</tbody></table>
    </>
  );
}

function ExportScreen({ summary }: { summary: Summary }) {
  const md = useMemo(() => {
    const L = [`# GraphOracle-AI — experiment report`, ``, `Provenance: ${summary.provenance.source} · ${summary.provenance.generated_at} · commit ${summary.provenance.git_commit ?? "n/a"}`, `Protocol: ${summary.provenance.protocol}`, ``, `## Dataset`, "```json", JSON.stringify(summary.dataset, null, 1), "```", ``, `## Methods (means over repetitions)`, ``,
      `| method | coverage | sel. risk | macro-F1 | eff. acc. | FAR | FRR | Brier | ECE |`, `|---|---|---|---|---|---|---|---|---|`,
      ...summary.methods.map((m) => `| ${m.method} | ${f3(m.decision_coverage)} | ${f3(m.selective_risk)} | ${f3(m.macro_f1)} | ${f3(m.accuracy_effective)} | ${f3(m.false_acceptance_rate)} | ${f3(m.false_rejection_rate)} | ${f3(m.brier)} | ${f3(m.ece)} |`)];
    return L.join("\n");
  }, [summary]);
  const dl = (name: string, content: string, type: string) => { const a = document.createElement("a"); a.href = URL.createObjectURL(new Blob([content], { type })); a.download = name; a.click(); };
  return (
    <>
      <h2>Report export</h2>
      <p className="lede">Exports are generated from the same stored outputs the screens display.</p>
      <div className="row"><button className="b primary" onClick={() => dl("graphoracle-report.md", md, "text/markdown")}>Download Markdown report</button><button className="b" onClick={() => dl("graphoracle-summary.json", JSON.stringify(summary, null, 1), "application/json")}>Download JSON summary</button></div>
      <pre className="code" style={{ padding: 12, marginTop: 14, whiteSpace: "pre-wrap" }}>{md}</pre>
    </>
  );
}
