import express from "express";
import cors from "cors";
import fs from "node:fs";
import path from "node:path";
import { ENGINE_URL, RESULTS_DIR, SNAPSHOT_DIR } from "./config.js";
import { getPool } from "./db.js";

const readJson = (p) => JSON.parse(fs.readFileSync(p, "utf8"));
const snap = (name) => readJson(path.join(SNAPSHOT_DIR, name));

function csv(p) {
  const [head, ...rows] = fs.readFileSync(p, "utf8").trim().split(/\r?\n/);
  const cols = head.split(",");
  return rows.map((r) => Object.fromEntries(r.split(",").map((v, i) => [cols[i], isNaN(+v) || v === "" ? v : +v])));
}

async function engine(pathname, init) {
  const r = await fetch(ENGINE_URL + pathname, init);
  if (!r.ok) throw Object.assign(new Error(await r.text()), { status: r.status });
  return r.json();
}

export function createApp({ fetchImpl } = {}) {
  if (fetchImpl) globalThis.fetch = fetchImpl;
  const app = express();
  app.use(cors());
  app.use(express.json({ limit: "5mb" }));
  const wrap = (fn) => (req, res) => fn(req, res).catch((e) => res.status(e.status || 500).json({ error: String(e.message || e) }));

  app.get("/api/health", wrap(async (_q, res) => {
    let db = "down", eng = "down";
    try { await getPool().query("select 1"); db = "up"; } catch { /* reported */ }
    try { await engine("/health"); eng = "up"; } catch { /* reported */ }
    res.json({ api: "up", db, engine: eng });
  }));

  // ---------------- stored experiment outputs (results/ produced by experiments/*.py)
  app.get("/api/summary", wrap(async (_q, res) => res.json(snap("summary.json"))));
  app.get("/api/bugs", wrap(async (_q, res) => res.json(snap("bugs.json"))));
  app.get("/api/bugs/:bug", wrap(async (q, res) => {
    const f = path.join(SNAPSHOT_DIR, "bugs", `${q.params.bug}.json`);
    if (!fs.existsSync(f)) return res.status(404).json({ error: "unknown bug" });
    res.json(readJson(f));
  }));
  app.get("/api/results/table/:name", wrap(async (q, res) => {
    const f = path.join(RESULTS_DIR, "tables", path.basename(q.params.name) + ".csv");
    if (!fs.existsSync(f)) return res.status(404).json({ error: "no such table" });
    res.json(csv(f));
  }));

  // ---------------- live analysis via the decision engine
  app.post("/api/cfg", wrap(async (q, res) => res.json(await engine("/cfg", {
    method: "POST", headers: { "content-type": "application/json" }, body: JSON.stringify(q.body) }))));

  app.post("/api/verify", wrap(async (q, res) => {
    const out = await engine("/verify", { method: "POST", headers: { "content-type": "application/json" }, body: JSON.stringify(q.body) });
    const pv = out.scores.find((s) => s.name === "oracle_validity")?.value ?? null;
    await getPool().query(
      "insert into verifications(instance_id, provider, model_version, verdict, action, p_valid, threshold, output, source) values ($1,$2,$3,$4,$5,$6,$7,$8,'live-engine')",
      [out.instance_id || q.body.instance_id || "?", out.provider, out.model_version, out.verdict.choice, out.action.choice, pv, out.threshold, out]);
    res.json(out);
  }));

  // ---------------- history & experiment records
  app.get("/api/history", wrap(async (_q, res) => {
    const v = await getPool().query("select id, instance_id, provider, model_version, verdict, action, p_valid, threshold, source, created_at from verifications order by id desc limit 200");
    const e = await getPool().query("select * from experiment_runs order by id desc limit 50");
    const c = await getPool().query("select run_id, count(*) as n from method_results group by run_id");
    const n = Object.fromEntries(c.rows.map((r) => [r.run_id, Number(r.n)]));
    res.json({ verifications: v.rows, runs: e.rows.map((r) => ({ ...r, n_methods: n[r.id] ?? 0 })) });
  }));

  app.post("/api/experiments/import", wrap(async (q, res) => {
    // registers a finished results/ directory as an experiment run with provenance
    const summary = csv(path.join(RESULTS_DIR, "tables", "summary_mean.csv"));
    const meta = fs.existsSync(path.join(RESULTS_DIR, "processed", "run_manifest.json"))
      ? readJson(path.join(RESULTS_DIR, "processed", "run_manifest.json")) : {};
    const r = await getPool().query(
      "insert into experiment_runs(name, protocol, git_commit, config, dataset_hash, finished_at, status) values ($1,$2,$3,$4,$5, now(), 'finished') returning id",
      [q.body?.name || "grouped-cv", meta.protocol || "grouped-cv", meta.git_commit || null, meta, meta.dataset_hash || null]);
    for (const row of summary) {
      await getPool().query("insert into method_results(run_id, method, metrics) values ($1,$2,$3)", [r.rows[0].id, row.method, row]);
    }
    res.json({ run_id: r.rows[0].id, methods: summary.length });
  }));

  app.get("/api/export/report", wrap(async (_q, res) => {
    const s = snap("summary.json");
    const lines = [`# GraphOracle-AI experiment report`, ``, `Source: ${s.provenance?.source ?? "results/"}`, ``,
      `| Method | Coverage | Sel. risk | Macro-F1 | FAR | FRR |`, `|---|---|---|---|---|---|`];
    for (const m of s.methods) lines.push(`| ${m.method} | ${fmt(m.decision_coverage)} | ${fmt(m.selective_risk)} | ${fmt(m.macro_f1)} | ${fmt(m.false_acceptance_rate)} | ${fmt(m.false_rejection_rate)} |`);
    res.type("text/markdown").send(lines.join("\n"));
  }));
  return app;
}
const fmt = (x) => (typeof x === "number" ? x.toFixed(3) : "–");
