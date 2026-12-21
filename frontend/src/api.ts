import type { BugRow, Instance, Summary, Verification } from "./types";

const params = new URLSearchParams(location.search);
let demo = params.get("demo") === "1" || import.meta.env.VITE_DEMO === "1";
export const isDemo = () => demo;

async function getJson<T>(live: string, fallback: string): Promise<T> {
  if (!demo) {
    try {
      const r = await fetch(live);
      if (r.ok) return (await r.json()) as T;
    } catch { /* fall through to snapshot */ }
    demo = true; // API unreachable -> explicit demonstration mode
  }
  const r = await fetch(fallback);
  if (!r.ok) throw new Error(`missing snapshot ${fallback}`);
  return (await r.json()) as T;
}

export const api = {
  summary: () => getJson<Summary>("/api/summary", "/demo/summary.json"),
  bugs: () => getJson<BugRow[]>("/api/bugs", "/demo/bugs.json"),
  bug: (id: string) => getJson<{ bug: string; instances: Instance[] }>(`/api/bugs/${id}`, `/demo/bugs/${id}.json`),
  async verifyLive(inst: Instance): Promise<Verification> {
    if (demo) throw new Error("Live verification needs the backend (docker compose up). Showing stored held-out output instead.");
    // send inference-time evidence only: ground-truth fields are stripped client-side as well
    const { label, label_cell, variant, parent, verification, ...evidence } = inst;
    void label; void label_cell; void variant; void parent; void verification;
    const r = await fetch("/api/verify", { method: "POST", headers: { "content-type": "application/json" }, body: JSON.stringify(evidence) });
    if (!r.ok) throw new Error(await r.text());
    return { ...(await r.json()), source: "live-engine" };
  },
  async history() {
    if (demo) return null;
    const r = await fetch("/api/history");
    return r.ok ? r.json() : null;
  },
  async cfgFromSource(source: string, method: string) {
    if (demo) throw new Error("CFG extraction of new code needs the backend.");
    const r = await fetch("/api/cfg", { method: "POST", headers: { "content-type": "application/json" }, body: JSON.stringify({ source, method }) });
    if (!r.ok) throw new Error(await r.text());
    return r.json();
  },
};
