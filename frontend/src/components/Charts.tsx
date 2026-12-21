import type { Summary } from "../types";

const COLORS: Record<string, string> = {
  B7_full: "#1b2330", B5_text: "#24527a", B6_graph: "#1f7a63", A1_noCFG: "#b4432f", A2_noReq: "#a77b12",
  A3_noExec: "#6a3fa0", X_execOnly: "#8a93a1", A4_noCalib: "#c98a6b",
};
export const colorOf = (m: string) => COLORS[m] ?? "#8a93a1";

export function RiskCoverage({ data, methods }: { data: Summary["risk_coverage"]; methods: string[] }) {
  const W = 520, H = 300, P = 40;
  const x = (c: number) => P + c * (W - P - 12);
  const maxR = Math.max(0.05, ...methods.flatMap((m) => data[m]?.risk ?? [0]));
  const y = (r: number) => H - P - (r / maxR) * (H - P - 12);
  return (
    <svg viewBox={`0 0 ${W} ${H}`} width="100%" role="img" aria-label="risk-coverage curves">
      <line x1={P} y1={H - P} x2={W - 8} y2={H - P} stroke="#1b2330" />
      <line x1={P} y1={10} x2={P} y2={H - P} stroke="#1b2330" />
      {[0, 0.25, 0.5, 0.75, 1].map((c) => (
        <g key={c}><text x={x(c)} y={H - P + 16} fontSize="10" textAnchor="middle" fontFamily="IBM Plex Mono">{c}</text></g>
      ))}
      {[0, maxR / 2, maxR].map((r) => (
        <text key={r} x={P - 6} y={y(r) + 3} fontSize="10" textAnchor="end" fontFamily="IBM Plex Mono">{r.toFixed(2)}</text>
      ))}
      <text x={W / 2} y={H - 4} fontSize="11" textAnchor="middle">decision coverage (fraction decided automatically)</text>
      <text x={12} y={H / 2} fontSize="11" textAnchor="middle" transform={`rotate(-90 12 ${H / 2})`}>selective risk</text>
      {methods.map((m) => {
        const d = data[m];
        if (!d) return null;
        const pts = d.coverage.map((c, i) => `${x(c).toFixed(1)},${y(d.risk[i]).toFixed(1)}`).join(" ");
        return <polyline key={m} points={pts} fill="none" stroke={colorOf(m)} strokeWidth={m === "B7_full" ? 2.4 : 1.4} />;
      })}
    </svg>
  );
}

export function Reliability({ data }: { data: { bin_mid: number[]; observed: number[]; count: number[] } }) {
  const S = 260, P = 34;
  const s = (v: number) => P + v * (S - P - 10);
  const yy = (v: number) => S - P - v * (S - P - 10);
  const maxC = Math.max(1, ...data.count);
  return (
    <svg viewBox={`0 0 ${S} ${S}`} width="100%" role="img" aria-label="reliability diagram">
      <line x1={s(0)} y1={yy(0)} x2={s(1)} y2={yy(1)} stroke="#8a93a1" strokeDasharray="4 3" />
      <line x1={P} y1={S - P} x2={S - 8} y2={S - P} stroke="#1b2330" />
      <line x1={P} y1={10} x2={P} y2={S - P} stroke="#1b2330" />
      {data.bin_mid.map((b, i) => (
        <g key={i}>
          <rect x={s(b) - 8} y={yy(data.count[i] / maxC * 0.25)} width={16} height={(data.count[i] / maxC * 0.25) * (S - P - 10)} fill="#ecE8de" />
          {data.count[i] > 0 && <circle cx={s(b)} cy={yy(data.observed[i])} r={4} fill="#1b2330" />}
        </g>
      ))}
      <text x={S / 2} y={S - 6} fontSize="10.5" textAnchor="middle">predicted P(valid)</text>
      <text x={10} y={S / 2} fontSize="10.5" textAnchor="middle" transform={`rotate(-90 10 ${S / 2})`}>observed valid rate</text>
    </svg>
  );
}

export function HBar({ value, max = 1, color = "#1b2330" }: { value: number; max?: number; color?: string }) {
  return <div className="bar"><div style={{ width: `${Math.max(0, Math.min(1, value / max)) * 100}%`, background: color }} /></div>;
}

export function Confusion({ m }: { m: Record<string, number | string> }) {
  const c = (k: string) => Number(m[`cm_${k}`] ?? 0);
  const cell = (v: number, good: boolean) => (
    <td className="num" style={{ background: good ? "#e1efe8" : v ? "#f6e3dc" : undefined, fontSize: 14 }}>{v.toFixed(1)}</td>
  );
  return (
    <table>
      <thead><tr><th>truth \ decision</th><th>VALID</th><th>INVALID</th><th>UNKNOWN (review)</th></tr></thead>
      <tbody>
        <tr><td>VALID</td>{cell(c("VV"), true)}{cell(c("VI"), false)}<td className="num">{c("V_abstain").toFixed(1)}</td></tr>
        <tr><td>INVALID</td>{cell(c("IV"), false)}{cell(c("II"), true)}<td className="num">{c("I_abstain").toFixed(1)}</td></tr>
      </tbody>
    </table>
  );
}
