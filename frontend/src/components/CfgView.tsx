import { useEffect, useRef } from "react";
import cytoscape from "cytoscape";
import type { Cfg } from "../types";

const KIND_COLOR: Record<string, string> = {
  ENTRY: "#1b2330", EXIT: "#1b2330", EXC_EXIT: "#b4432f", COND: "#24527a", LOOP: "#24527a", SWITCH: "#24527a",
  RETURN: "#1f7a63", THROW: "#b4432f", CATCH: "#a77b12", FINALLY: "#a77b12", STMT: "#8a93a1",
};

export function covState(cfgLine: number, coverage: Record<string, number[]>) {
  const c = coverage[String(cfgLine)];
  if (!c) return "none";
  if (c[1] === 0) return "miss";
  if (c[2] > 0) return "part";
  return "cov";
}

export default function CfgView({ cfg, coverage, onSelect }: { cfg: Cfg; coverage?: Record<string, number[]>; onSelect?: (line: number) => void }) {
  const ref = useRef<HTMLDivElement>(null);
  useEffect(() => {
    if (!ref.current) return;
    const elements: cytoscape.ElementDefinition[] = [
      ...cfg.nodes.map((n) => {
        const st = coverage && n.start_line ? covState(n.start_line, coverage) : "none";
        return { data: { id: `n${n.id}`, label: n.kind === "STMT" ? n.label : `${n.kind}${n.label && !["entry", "exit", "exceptional exit"].includes(n.label) ? ": " + n.label : ""}`, kind: n.kind, line: n.start_line, cov: st } };
      }),
      ...cfg.edges.map((e, i) => ({ data: { id: `e${i}`, source: `n${e.src}`, target: `n${e.dst}`, kind: e.kind } })),
    ];
    const cy = cytoscape({
      container: ref.current, elements, wheelSensitivity: 0.2,
      layout: { name: "breadthfirst", directed: true, roots: [`n${cfg.entry}`], spacingFactor: 0.9, avoidOverlap: true } as cytoscape.LayoutOptions,
      style: [
        { selector: "node", style: { label: "data(label)", "font-family": "IBM Plex Mono", "font-size": 8, "text-wrap": "ellipsis", "text-max-width": "150px", "text-valign": "center", color: "#1b2330", width: 168, height: 22, shape: "round-rectangle", "background-color": "#fffdf8", "border-width": 1.5, "border-color": (n: cytoscape.NodeSingular) => KIND_COLOR[n.data("kind")] ?? "#8a93a1" } },
        { selector: 'node[kind="COND"], node[kind="LOOP"], node[kind="SWITCH"]', style: { shape: "diamond", width: 170, height: 36 } },
        { selector: 'node[cov="cov"]', style: { "background-color": "#d9ede6" } },
        { selector: 'node[cov="part"]', style: { "background-color": "#f6ecd0" } },
        { selector: 'node[cov="miss"]', style: { "background-color": "#f5dcd5" } },
        { selector: "edge", style: { width: 1.2, "curve-style": "bezier", "target-arrow-shape": "triangle", "arrow-scale": 0.7, "line-color": "#8a93a1", "target-arrow-color": "#8a93a1", label: "data(kind)", "font-size": 7, "font-family": "IBM Plex Mono", color: "#4a5566", "text-background-color": "#fffdf8", "text-background-opacity": 1 } },
        { selector: 'edge[kind="SEQ"]', style: { label: "" } },
        { selector: 'edge[kind="TRUE"]', style: { "line-color": "#1f7a63", "target-arrow-color": "#1f7a63" } },
        { selector: 'edge[kind="FALSE"]', style: { "line-color": "#b4432f", "target-arrow-color": "#b4432f" } },
        { selector: 'edge[kind="EXC"], edge[kind="THROW"]', style: { "line-style": "dashed", "line-color": "#b4432f", "target-arrow-color": "#b4432f" } },
        { selector: 'edge[kind="BACK"]', style: { "line-color": "#24527a", "target-arrow-color": "#24527a", "curve-style": "unbundled-bezier" } },
      ],
    });
    cy.on("tap", "node", (e) => onSelect?.(e.target.data("line")));
    return () => cy.destroy();
  }, [cfg, coverage, onSelect]);
  return (
    <>
      <div ref={ref} className="cy" />
      <div className="legend">
        <span><i style={{ background: "#d9ede6" }} />executed by test (implementation under test)</span>
        <span><i style={{ background: "#f6ecd0" }} />predicate partly covered</span>
        <span><i style={{ background: "#f5dcd5" }} />not executed</span>
        <span><i style={{ border: "1.5px solid #24527a" }} />predicate / loop</span>
        <span>— dashed red: exception edge</span>
      </div>
    </>
  );
}

export function exportCfg(cfg: Cfg) {
  const blob = new Blob([JSON.stringify(cfg, null, 1)], { type: "application/json" });
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob);
  a.download = `${cfg.method.replace(/[^\w.]+/g, "_")}.cfg.json`;
  a.click();
}

export function toGraphML(cfg: Cfg) {
  const esc = (s: string) => s.replace(/[<>&"]/g, (c) => ({ "<": "&lt;", ">": "&gt;", "&": "&amp;", '"': "&quot;" }[c]!));
  const lines = ['<?xml version="1.0" encoding="UTF-8"?>', '<graphml xmlns="http://graphml.graphdrawing.org/xmlns">',
    '<key id="kind" for="node" attr.name="kind" attr.type="string"/>', '<key id="label" for="node" attr.name="label" attr.type="string"/>',
    '<key id="ekind" for="edge" attr.name="kind" attr.type="string"/>', `<graph id="${esc(cfg.method)}" edgedefault="directed">`,
    ...cfg.nodes.map((n) => `<node id="n${n.id}"><data key="kind">${n.kind}</data><data key="label">${esc(n.label)}</data></node>`),
    ...cfg.edges.map((e, i) => `<edge id="e${i}" source="n${e.src}" target="n${e.dst}"><data key="ekind">${e.kind}</data></edge>`), "</graph>", "</graphml>"];
  const a = document.createElement("a");
  a.href = URL.createObjectURL(new Blob([lines.join("\n")], { type: "application/xml" }));
  a.download = `${cfg.method.replace(/[^\w.]+/g, "_")}.graphml`;
  a.click();
}
