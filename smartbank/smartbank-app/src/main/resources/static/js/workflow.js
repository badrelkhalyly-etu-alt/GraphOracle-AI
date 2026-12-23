/* End-to-End Verification Workflow: stage graph fed by run_manifest.json + verification_<variant>.json (read-only). */
(() => {
  const $ = id => document.getElementById(id);
  const {esc, badge} = GOA;
  const S = {runs: [], run: null, data: {}, man: null, cy: null};

  // id, label, group, timing key(s) in meta.stage_seconds, inputs, outputs, envisaged(not executed for SmartBank)
  const N = [
    ['app', 'Java Application Under Test\n(SmartBank, Java 17)', 'in'],
    ['src', 'Java Source Code\nand Javadoc', 'in'],
    ['sta', 'Static Code Analysis\n(tree-sitter)', 'cfg'], ['cfgx', 'Automatic CFG Extraction', 'cfg'],
    ['cfgv', 'CFG Visualization', 'cfg'], ['path', 'Branch and Path Inspection', 'cfg'],
    ['gen', 'External Test Generator\n(EvoSuite, Randoop…)', 'tst', true], ['dev', 'Human Developer or LLM', 'tst'],
    ['tests', 'Candidate JUnit Tests', 'tst'], ['extr', 'Individual Assertion Extraction', 'tst'],
    ['exec', 'Test Execution\n(JUnit + JaCoCo)', 'tst'], ['res', 'Execution Results\n(pass / fail / error)', 'tst'],
    ['req', 'Functional Requirements\n(Javadoc)', 'sem'], ['foc', 'Focal Method Identification', 'sem'],
    ['sem', 'Semantic Evidence Extraction', 'sem'],
    ['eng', 'GraphOracle-AI Verification Engine\n(frozen SEV, SHA-256 checked)', 'eng'], ['soeg', 'SOEG\n(Semantic Oracle Evidence Graph)', 'eng'],
    ['fus', 'Evidence Fusion\n(text · SOEG · execution)', 'eng'], ['cal', 'Calibrated Validity Estimation\np(valid)', 'eng'],
    ['dec', 'Uncertainty-Aware Decision\n(τV, τI)', 'eng'],
    ['ACCEPT', 'ACCEPT', 'out'], ['REJECT', 'REJECT', 'out'], ['HUMAN_REVIEW', 'HUMAN_REVIEW', 'out'], ['BUG_FINDING', 'BUG_FINDING', 'out']];
  const E = [['app', 'src'], ['src', 'sta'], ['sta', 'cfgx'], ['cfgx', 'cfgv'], ['cfgv', 'path'], ['src', 'gen'], ['src', 'dev'],
    ['gen', 'tests'], ['dev', 'tests'], ['tests', 'extr'], ['extr', 'exec'], ['exec', 'res'], ['src', 'req'], ['extr', 'foc'],
    ['req', 'foc'], ['foc', 'sem'], ['sta', 'sem', 'AST facts'], ['extr', 'sem', 'assertion'], ['res', 'eng'], ['sem', 'eng'],
    ['eng', 'soeg'], ['soeg', 'fus'], ['fus', 'cal'], ['cal', 'dec'],
    ['dec', 'ACCEPT'], ['dec', 'REJECT'], ['dec', 'HUMAN_REVIEW'], ['dec', 'BUG_FINDING']];
  // Fixed positions (same rows as Fig. 5 of the manuscript): planar drawing, no edge crosses another edge or a node.
  const POS = {app: [0, 0], src: [0, 120], gen: [0, 330],
    sta: [205, 0], cfgx: [410, 0], cfgv: [615, 0], path: [820, 0],
    req: [205, 120], foc: [410, 120], sem: [615, 120],
    dev: [205, 205], tests: [410, 205], extr: [615, 205], exec: [820, 205], res: [1025, 205],
    eng: [1250, 120], soeg: [1250, 205], fus: [1250, 290], cal: [1250, 375], dec: [1250, 460],
    ACCEPT: [1055, 560], REJECT: [1185, 560], HUMAN_REVIEW: [1315, 560], BUG_FINDING: [1445, 560]};
  const COL = {in: '#E0E7FF', cfg: '#F3E8FF', tst: '#FEF3C7', sem: '#DCFCE7', eng: '#DBEAFE'};

  const IO = {
    app: ['SmartBank modules smartbank-core (correct: src/main/java, defective: src/defective/java)', 'Java sources'],
    src: ['Java files of the implementation under test', 'Method bodies and Javadoc requirements'],
    sta: ['Focal method source', 'tree-sitter AST'], cfgx: ['AST of the focal method', 'CFG nodes / edges / metrics (cfg in verification JSON, cfg/*.svg)'],
    cfgv: ['CFG + JaCoCo line counters', 'Coloured CFG (covered / partial / not covered)'], path: ['CFG, coverage of the test execution', 'Branches and paths for human inspection; supports human review — not a SEV input'],
    gen: ['—', 'Not executed for SmartBank: the demonstration oracles are hand-written'], dev: ['Requirements, sources', 'Hand-written JUnit 4 oracles (graphoracle-oracles/)'],
    tests: ['graphoracle-oracles/src/test/java', 'Test classes and methods'], extr: ['Test classes', 'One instance per assertion (assertion id, source, expected, actual)'],
    exec: ['Instrumented tests, implementation under test', 'JUnit status per assertion, JaCoCo counters'], res: ['JUnit reports', 'x_pass / x_fail / x_error (execution channel)'],
    req: ['Javadoc of the focal method', 'Requirement text'], foc: ['Assertion actual expression, sources', 'Focal method + lines'],
    sem: ['Requirement, expected value, focal AST facts', 'sg_* features'],
    eng: ['Assertion instances, execution results, semantic evidence', 'Model loaded after SHA-256 check'], soeg: ['sg_* evidence', 'SOEG channel score (z)'],
    fus: ['text z, SOEG z, execution z', 'Convex fusion, weights text 0.2212 / SOEG 0.3759 / execution 0.4029'], cal: ['Fused score', 'p(valid)'],
    dec: ['p(valid), τV = 0.6846, τI = 1.0, JUnit status', 'VALID / INVALID / abstention → action']};

  function timing(id, meta) {
    const s = meta.stage_seconds || {}, st = S.man ? Object.fromEntries(S.man.stages.map(x => [x.stage, x])) : {};
    const v = $('variant').value, br = st['02_bridge_' + v];
    const t = {
      eng: ['model_load_and_sha256_check', st['01_model_integrity'] ? `run-level SHA-256 check: ${st['01_model_integrity'].seconds} s, exit ${st['01_model_integrity'].exit_code}` : ''],
      extr: ['assertion_extraction'], exec: ['test_execution_under_test_with_jacoco', 'Reference execution (labels for evaluation only, never a model input): ' + (s.test_execution_reference_labels_only ?? 'n/a') + ' s'],
      res: ['test_execution_under_test_with_jacoco'], foc: ['focal_resolution_javadoc_cfg_instances', 'timed together with Javadoc reading, CFG extraction and instance building'],
      sem: ['focal_resolution_javadoc_cfg_instances', 'timed together'], cfgx: ['focal_resolution_javadoc_cfg_instances', 'timed together'], req: ['focal_resolution_javadoc_cfg_instances', 'timed together'],
      soeg: ['sev_scoring', 'SOEG, fusion, calibration and decision are timed together'], fus: ['sev_scoring', 'timed together'], cal: ['sev_scoring', 'timed together'], dec: ['sev_scoring', 'timed together']}[id];
    const out = [];
    if (t) out.push(`<tr><td>Duration</td><td>${s[t[0]] !== undefined ? s[t[0]] + ' s' : 'n/a'} <span class="small">(${esc(t[0])})</span>${t[1] ? '<br><span class="small">' + esc(t[1]) + '</span>' : ''}</td></tr>`);
    if (br) out.push(`<tr><td>Engine stage</td><td>02_bridge_${v}: ${br.seconds} s, exit ${br.exit_code}${br.error ? ', error: ' + esc(br.error) : ''}</td></tr>`);
    return out.join('');
  }

  function build() {
    const el = N.map(([id, label, g, env]) => ({data: {id, label, g, env: env ? 1 : 0}}));
    E.forEach(([a, b, l], i) => el.push({data: {id: 'e' + i, source: a, target: b, label: l || '', dash: a === 'gen' ? 1 : 0}}));
    el.forEach(x => { if (!x.data.source) x.position = {x: POS[x.data.id][0], y: POS[x.data.id][1]}; });
    S.cy = cytoscape({container: $('wf'), elements: el, wheelSensitivity: 0.25,
      layout: {name: 'preset', fit: true, padding: 20},
      style: [
        {selector: 'node', style: {'label': 'data(label)', 'text-wrap': 'wrap', 'text-max-width': 170, 'font-size': 12.5, 'text-valign': 'center',
          'shape': 'round-rectangle', 'width': 182, 'height': 52, 'border-width': 1.3, 'border-color': '#334155', 'background-color': '#fff'}},
        ...Object.entries(COL).map(([g, c]) => ({selector: `node[g="${g}"]`, style: {'background-color': c}})),
        {selector: 'node[env=1]', style: {'border-style': 'dashed', 'color': '#64748B'}},
        ...Object.entries(GOA.ACT).map(([a, c]) => ({selector: `#${a}`, style: {'background-color': c, 'color': '#fff', 'font-weight': 700, 'width': 120}})),
        {selector: 'edge', style: {'curve-style': 'straight', 'target-arrow-shape': 'triangle', 'width': 1.3, 'line-color': '#64748B', 'target-arrow-color': '#64748B',
          'label': 'data(label)', 'font-size': 9, 'text-background-color': '#fff', 'text-background-opacity': 1, 'text-background-padding': 2}},
        {selector: 'edge[dash=1]', style: {'line-style': 'dashed'}},
        {selector: '.ok', style: {'border-color': '#15803D', 'border-width': 2.5}}, {selector: '.err', style: {'border-color': '#B91C1C', 'border-width': 3}},
        {selector: 'node.on', style: {'background-color': '#FDE68A', 'border-color': '#F59E0B', 'border-width': 4}},
        {selector: 'edge.on', style: {'line-color': '#F59E0B', 'target-arrow-color': '#F59E0B', 'width': 4}},
        {selector: 'node.act', style: {'border-color': '#F59E0B', 'border-width': 6}},
        {selector: ':selected', style: {'overlay-color': '#0FA3A3', 'overlay-opacity': 0.15}}]});
    S.cy.on('tap', 'node', e => stage(e.target.id()));
  }

  const cur = () => { const rs = (S.data[$('variant').value] || {results: []}).results; return rs.find(r => key(r) === $('asr').value); };
  const key = r => `${r.test_class}::${r.test_method}@${r.assertion_id}`;
  const aid = r => String(r.assertion_id).split('@').pop();

  function stage(id) {
    const n = N.find(x => x[0] === id), d = S.data[$('variant').value], meta = d.meta, r = cur();
    $('st').textContent = n[1].replace('\n', ' ');
    if (GOA.ACT[id]) {
      const c = d.results.filter(x => x.action === id);
      $('stage').innerHTML = `<p>${badge(id)} ${c.length} assertion(s) of ${d.results.length}</p><table class="t">` +
        c.map(x => `<tr><td>${esc(x.test_method)} #${aid(x)}</td><td>${x.probability_valid.toFixed(4)}</td><td>${x.junit_status_under_test}</td></tr>`).join('') + '</table>' +
        (id === 'HUMAN_REVIEW' ? '<p class="small">Abstentions are never counted as automatic bug detections.</p>' : '');
      return;
    }
    const io = IO[id] || ['', ''];
    const status = n[3] ? 'not executed (envisaged)' : (['path', 'cfgv'].includes(id) ? 'visualisation (this application and viewer)' : (S.man ? (S.man.exit_code === 0 ? 'completed' : 'failed') : 'completed (recorded run, no manifest)'));
    let a = '';
    if (r) {
      const v = {
        extr: `<code>${esc(r.assertion_source)}</code>`, exec: `JUnit ${r.junit_status_under_test}`, res: `JUnit ${r.junit_status_under_test}`,
        tests: `${esc(r.test_class)}.${esc(r.test_method)}`, foc: `${esc(r.focal_method)} lines ${r.focal_lines.join('–')}`,
        req: esc((r.requirement_text || '').slice(0, 220)), sem: Object.entries(r.soeg_features).filter(([, x]) => x).map(([k, x]) => `${esc(k)}=${x}`).join(', '),
        cfgx: `${r.cfg.nodes.length} nodes, ${r.cfg.edges.length} edges, cyclomatic ${r.cfg.metrics.cyclomatic_graph}`, cfgv: `<a href="/analysis?op=cfg">open in GraphOracle-AI Analysis</a>`,
        soeg: `z = ${r.channel_decision_values.soeg}`, fus: `z text ${r.channel_decision_values.text}, SOEG ${r.channel_decision_values.soeg}, exec ${r.channel_decision_values.execution}`,
        cal: `p(valid) = ${r.probability_valid.toFixed(4)}`, dec: `${esc(r.verdict)} → ${badge(r.action)}`, eng: `sha256 ${esc(meta.sha256.slice(0, 16))}…`}[id];
      if (v) a = `<tr><td>Selected assertion</td><td>${v}</td></tr>`;
    }
    $('stage').innerHTML = `<table class="kv"><tr><td>Status</td><td><b>${esc(status)}</b></td></tr><tr><td>Inputs</td><td>${esc(io[0])}</td></tr>
      <tr><td>Outputs</td><td>${esc(io[1])}</td></tr>${n[3] ? '' : timing(id, meta)}${a}
      <tr><td>Errors</td><td>${S.man ? esc(S.man.stages.filter(x => x.exit_code !== 0).map(x => x.stage + ': ' + x.error).join('; ') || 'none') : 'n/a (recorded run)'}${meta.excluded && meta.excluded.length && ['extr', 'foc'].includes(id) ? '<br>Excluded: ' + meta.excluded.map(x => esc(x.assertion) + ' (' + esc(x.reason) + ')').join('; ') : ''}</td></tr></table>`;
  }

  function follow() {
    S.cy.elements().removeClass('on act');
    const r = cur(); if (!r) return;
    const p = ['app', 'src', 'dev', 'tests', 'extr', 'exec', 'res', 'req', 'foc', 'sem', 'eng', 'soeg', 'fus', 'cal', 'dec', r.action];
    p.forEach(id => S.cy.$id(id).addClass(id === r.action ? 'act' : 'on'));
    S.cy.edges().filter(e => p.includes(e.source().id()) && p.includes(e.target().id())).addClass('on');
    stage('dec');
  }

  async function loadRun() {
    S.run = S.runs[+$('run').value]; S.data = {}; S.man = null;
    for (const v of ['defective', 'correct']) if (S.run.files.includes(`verification_${v}.json`)) S.data[v] = await GOA.runJson(S.run, `verification_${v}.json`);
    if (S.run.has_manifest) S.man = await GOA.runJson(S.run, 'run_manifest.json');
    S.cy.nodes().removeClass('ok err');
    if (S.man) S.cy.nodes().filter(n => !n.data('env') && !GOA.ACT[n.id()]).addClass(S.man.exit_code === 0 ? 'ok' : 'err');
    fill();
  }
  function fill() {
    const rs = S.data[$('variant').value].results;
    $('asr').innerHTML = '<option value="">— none —</option>' + rs.map(r => `<option value="${esc(key(r))}">${esc(r.test_class.split('.').pop())}.${esc(r.test_method)} #${aid(r)} → ${r.action}</option>`).join('');
    follow(); stage('eng');
  }

  build();
  GOA.runs().then(async rs => {
    S.runs = rs;
    $('run').innerHTML = rs.map((r, i) => `<option value="${i}">${esc(r.mode)} / ${esc(r.id)} (${esc(r.generated_at)})</option>`).join('');
    await loadRun();
  });
  $('run').onchange = loadRun; $('variant').onchange = fill; $('asr').onchange = follow;
  $('fit').onclick = () => S.cy.fit(undefined, 20);
  $('png').onclick = () => GOA.download('end_to_end_workflow.png', S.cy.png({full: true, scale: 2, bg: '#fff'}));
  $('svg').onclick = () => GOA.download('end_to_end_workflow.svg', S.cy.svg({full: true, bg: '#fff'}), true);
})();
