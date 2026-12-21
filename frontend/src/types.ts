export type CfgNode = { id: number; kind: string; label: string; start_line: number; end_line: number };
export type CfgEdge = { src: number; dst: number; kind: string };
export type Cfg = { method: string; entry: number; exit: number; exc_exit: number; nodes: CfgNode[]; edges: CfgEdge[]; metrics: Record<string, number> };
export type Bool = { question: string; value: boolean; probability: number | null; kind: string; evidence: string[] };
export type Choice = { question: string; options: string[]; choice: string; probabilities: Record<string, number>; evidence: string[] };
export type Score = { name: string; value: number; kind: string; evidence?: string[] };
export type Verification = {
  instance_id: string; provider: string; booleans: Bool[]; verdict: Choice; action: Choice; scores: Score[];
  explanation: [string, number][]; threshold: number; latency_ms: number; model_version: string; source?: string;
};
export type Instance = {
  instance_id: string; bug: string; test_class: string; test_method: string; assert_id: string;
  assert_kind: string; assert_text: string; expected: string; actual: string; traced_from: string;
  focal: { file: string; class: string; method: string; signature: string; start_line: number; end_line: number; resolution: string };
  requirement: string; method_source: string; cfg: Cfg; coverage: Record<string, [number, number, number, number]>;
  exec_buggy: "P" | "F" | "E"; mutation_score?: number | null; n_mutants?: number;
  // ground truth: shown only in evaluation views
  label: "VALID" | "INVALID"; label_cell: string; variant: string; parent: string;
  verification?: Verification;
};
export type BugRow = { project: string; bug: number; status: string; reason?: string; n_instances?: number; report_id?: string; report_url?: string; revision_buggy?: string; revision_fixed?: string };
export type MethodRow = Record<string, number | string> & { method: string };
export type Summary = {
  provenance: { source: string; generated_at: string; git_commit?: string; protocol: string };
  dataset: Record<string, unknown>;
  methods: MethodRow[];
  ci: Record<string, Record<string, number>>;
  risk_coverage: Record<string, { coverage: number[]; risk: number[] }>;
  reliability: Record<string, { bin_mid: number[]; observed: number[]; count: number[] }>;
  paired: Record<string, string | number>[];
  external?: { methods: MethodRow[]; note: string } | null;
  defense_examples: Record<string, string>;
};
