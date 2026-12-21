import { covState } from "./CfgView";

export default function Code({ source, firstLine, coverage, highlight }: { source: string; firstLine: number; coverage?: Record<string, number[]>; highlight?: number | null }) {
  return (
    <pre className="code">
      {source.split("\n").map((l, i) => {
        const no = firstLine + i;
        const st = coverage ? covState(no, coverage) : "none";
        return (
          <span key={i} className={`ln ${st === "none" ? "" : st}`} style={highlight === no ? { outline: "2px solid #24527a" } : undefined}>
            <span className="no">{no}</span>{l}
          </span>
        );
      })}
    </pre>
  );
}
