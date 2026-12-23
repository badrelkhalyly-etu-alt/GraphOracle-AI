/* Shared helpers of the GraphOracle-AI pages: read-only access to engine outputs + graph builders. */
const GOA = (() => {
  if (window.cytoscapeDagre) cytoscape.use(cytoscapeDagre);
  if (window.cytoscapeSvg) cytoscape.use(cytoscapeSvg);
  const esc = s => String(s ?? '').replace(/[&<>"]/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;'}[c]));
  const j = async (u, o) => { const r = await fetch(u, o); const t = await r.json(); if (!r.ok) throw new Error(t.error || r.status); return t; };
  const runs = () => j('/api/analysis/runs');
  const runJson = (run, name) => j(`/api/analysis/run-file?base=${encodeURIComponent(run.base)}&name=${encodeURIComponent(name)}`);
  const ACT = {ACCEPT: '#15803D', REJECT: '#B91C1C', HUMAN_REVIEW: '#C2410C', BUG_FINDING: '#1D4ED8'};
  const badge = a => `<span class="act ${a}">${a}</span>`;
  const slug = s => s.replace(/[^A-Za-z0-9_-]+/g, '_').replace(/^_+|_+$/g, '').slice(0, 120);

  function cfgElements(r) {
    const cov = {}; Object.entries(r.coverage || {}).forEach(([k, v]) => cov[+k] = v);
    const el = [];
    r.cfg.nodes.forEach(n => {
      const lines = n.start_line ? Array.from({length: n.end_line - n.start_line + 1}, (_, i) => n.start_line + i) : [];
      const cs = lines.filter(l => cov[l]).map(l => cov[l]);
      let st = 'special';
      if (lines.length) {
        if (!cs.length) st = 'nocounter';
        else { const ci = cs.reduce((a, c) => a + c[1], 0), mb = cs.reduce((a, c) => a + c[2], 0), cb = cs.reduce((a, c) => a + c[3], 0);
               st = ci === 0 ? 'uncovered' : (mb > 0 && cb > 0 ? 'partial' : 'covered'); }
      }
      const lab = n.label.length > 52 ? n.label.slice(0, 49) + '…' : n.label;
      el.push({data: {id: 'n' + n.id, label: `${n.kind}${n.start_line ? ' L' + n.start_line : ''}\n${lab}`, kind: n.kind, cov: st,
                      start: n.start_line, end: n.end_line, full: n.label}});
    });
    // Layout only: each implicit exceptional edge points to a local copy of EXC_EXIT, so 'exc' edges do not cross the
    // other edges. Every edge of the recorded CFG is drawn; the metrics come from the engine, not from this drawing.
    r.cfg.edges.forEach((e, i) => {
      let dst = 'n' + e.dst;
      if (e.kind === 'EXC') { dst = 'xc' + i; el.push({data: {id: dst, label: 'EXC_EXIT', kind: 'EXC_COPY', cov: 'special'}}); }
      el.push({data: {id: 'e' + i, source: 'n' + e.src, target: dst, kind: e.kind,
                      label: ['TRUE', 'FALSE', 'THROW', 'RETURN', 'EXC'].includes(e.kind) ? e.kind : ''}});
    });
    return el;
  }
  const cfgStyle = [
    {selector: 'node', style: {'label': 'data(label)', 'text-wrap': 'wrap', 'text-max-width': 210, 'font-size': 9, 'text-valign': 'center',
      'shape': 'round-rectangle', 'width': 230, 'height': 44, 'background-color': '#fff', 'border-width': 1.5, 'border-color': '#334155'}},
    {selector: 'node[kind="COND"]', style: {'shape': 'diamond', 'width': 250, 'height': 70, 'border-color': '#1D4ED8'}},
    {selector: 'node[kind="ENTRY"],node[kind="EXIT"],node[kind="EXC_EXIT"]', style: {'shape': 'ellipse', 'width': 120, 'background-color': '#E2E8F0'}},
    {selector: 'node[kind="THROW"],node[kind="CATCH"]', style: {'border-color': '#B91C1C'}},
    {selector: 'node[kind="EXC_COPY"]', style: {'width': 80, 'height': 22, 'font-size': 8, 'border-style': 'dashed', 'border-color': '#94A3B8',
      'background-color': '#F1F5F9', 'color': '#475569'}},
    {selector: 'node[cov="covered"]', style: {'background-color': '#BBF7D0'}}, {selector: 'node[cov="partial"]', style: {'background-color': '#FDE68A'}},
    {selector: 'node[cov="uncovered"]', style: {'background-color': '#FECACA'}},
    {selector: 'edge', style: {'curve-style': 'bezier', 'target-arrow-shape': 'triangle', 'width': 1.4, 'line-color': '#475569',
      'target-arrow-color': '#475569', 'label': 'data(label)', 'font-size': 8, 'text-background-color': '#fff', 'text-background-opacity': 1}},
    {selector: 'edge[kind="TRUE"]', style: {'line-color': '#15803D', 'target-arrow-color': '#15803D', 'color': '#15803D'}},
    {selector: 'edge[kind="FALSE"]', style: {'line-color': '#B91C1C', 'target-arrow-color': '#B91C1C', 'color': '#B91C1C'}},
    {selector: 'edge[kind="EXC"]', style: {'line-style': 'dashed', 'line-color': '#94A3B8', 'target-arrow-color': '#94A3B8', 'width': 0.8}},
    {selector: ':selected', style: {'border-width': 4, 'border-color': '#F59E0B'}}];

  const SOEG_T = {sg_exp_in_doc: 'req', sg_doc_example_agree: 'req', sg_null_rule_agree: 'req', sg_doc_never_null_contradict: 'req',
    sg_bool_doc_polarity: 'req', sg_doc_throws_on_arg: 'req', sg_type_mismatch: 'foc', sg_exp_is_return_const: 'foc',
    sg_exp_near_pred_const: 'foc', sg_exp_eq_pred_const: 'foc', sg_arg_is_pred_boundary: 'foc'};
  function soegElements(r) {
    const el = [
      {data: {id: 'req', label: `Requirement (Javadoc)\n${r.requirement_id || ''}`, cat: 'req'}},
      {data: {id: 'asr', label: 'Assertion\n' + r.assertion_source.slice(0, 60), cat: 'asr'}},
      {data: {id: 'exp', label: 'Expected value\n' + (r.expected || '-').slice(0, 40), cat: 'val'}},
      {data: {id: 'act', label: 'Actual expression\n' + (r.actual_expression || '-').slice(0, 40), cat: 'val'}},
      {data: {id: 'foc', label: 'Focal method\n' + r.focal_method.slice(0, 48), cat: 'struct'}},
      {data: {id: 's1', source: 'asr', target: 'exp', label: 'expects'}}, {data: {id: 's2', source: 'asr', target: 'act', label: 'evaluates'}},
      {data: {id: 's3', source: 'act', target: 'foc', label: 'calls'}}, {data: {id: 's4', source: 'req', target: 'foc', label: 'documents'}}];
    let k = 5;
    Object.entries(SOEG_T).forEach(([key, tgt]) => { const v = r.soeg_features[key]; if (!v) return;
      const contra = v < 0 || key === 'sg_type_mismatch' || key === 'sg_doc_never_null_contradict';
      el.push({data: {id: 's' + (k++), source: 'exp', target: tgt, label: `${key}=${v}`, rel: contra ? 'contra' : 'support'}}); });
    return el;
  }
  const soegStyle = [
    {selector: 'node', style: {'label': 'data(label)', 'text-wrap': 'wrap', 'text-max-width': 200, 'font-size': 10, 'text-valign': 'center',
      'shape': 'round-rectangle', 'width': 220, 'height': 52, 'border-width': 1.2, 'border-color': '#334155'}},
    {selector: 'node[cat="req"]', style: {'background-color': '#FEF3C7'}}, {selector: 'node[cat="asr"]', style: {'background-color': '#E0E7FF'}},
    {selector: 'node[cat="val"]', style: {'background-color': '#DBEAFE'}}, {selector: 'node[cat="struct"]', style: {'background-color': '#D1FAE5'}},
    {selector: 'edge', style: {'curve-style': 'bezier', 'target-arrow-shape': 'triangle', 'label': 'data(label)', 'font-size': 9,
      'line-color': '#64748B', 'target-arrow-color': '#64748B', 'text-background-color': '#fff', 'text-background-opacity': 1}},
    {selector: 'edge[rel="support"]', style: {'line-color': '#15803D', 'target-arrow-color': '#15803D', 'width': 2.5}},
    {selector: 'edge[rel="contra"]', style: {'line-color': '#B91C1C', 'target-arrow-color': '#B91C1C', 'width': 2.5}}];

  function graph(container, elements, style, rankDir) {
    return cytoscape({container, elements, style, wheelSensitivity: 0.25,
      layout: {name: window.cytoscapeDagre ? 'dagre' : 'breadthfirst', rankDir: rankDir || 'TB', nodeSep: 30, rankSep: 46}});
  }
  function download(name, dataUrlOrText, isText) {
    const a = document.createElement('a');
    a.href = isText ? URL.createObjectURL(new Blob([dataUrlOrText], {type: 'image/svg+xml'})) : dataUrlOrText;
    a.download = name; a.click();
  }
  return {esc, j, runs, runJson, ACT, badge, slug, cfgElements, cfgStyle, soegElements, soegStyle, graph, download};
})();
