/* GraphOracle-AI Analysis page. Reads engine outputs only; the two "Run" buttons call predefined server operations. */
(() => {
  const $ = id => document.getElementById(id);
  const {esc, badge} = GOA;
  const S = {runs: [], run: null, data: {}, metrics: null, op: 'source', live: false, cy: null};

  const results = () => (S.data[$('variant').value] || {results: []}).results;
  const sel = () => results().filter(r => r.java_class === $('cls').value && r.focal_method === $('mth').value);
  const cur = () => { const k = $('asr').value; return results().find(r => key(r) === k) || sel()[0]; };
  const key = r => `${r.test_class}::${r.test_method}@${r.assertion_id}`;
  const aid = r => String(r.assertion_id).split('@').pop();
  const L = (t, h) => { $('lt').textContent = t; $('left').innerHTML = h; };
  const R = (t, h) => { $('rt').textContent = t; $('right').innerHTML = h; };
  const setProv = live => { S.live = live; const p = $('prov');
    p.className = 'prov ' + (live ? 'live' : 'rec');
    p.textContent = live ? 'Live inference — run started from this page' : 'Recorded inference results'; };

  async function loadRuns(prefer) {
    S.runs = await GOA.runs();
    $('run').innerHTML = S.runs.map((r, i) => `<option value="${i}">${esc(r.mode)} / ${esc(r.id)} (${esc(r.generated_at)})</option>`).join('');
    const i = prefer ? S.runs.findIndex(r => r.id === prefer) : 0;
    $('run').value = Math.max(0, i);
    await selectRun();
  }
  async function selectRun() {
    S.run = S.runs[+$('run').value];
    S.data = {}; S.metrics = null;
    for (const v of ['defective', 'correct']) {
      if (S.run.files.includes(`verification_${v}.json`)) S.data[v] = await GOA.runJson(S.run, `verification_${v}.json`);
    }
    if (S.run.files.includes('execution_metrics.json')) S.metrics = await GOA.runJson(S.run, 'execution_metrics.json');
    const m = Object.values(S.data)[0].meta;
    $('runinfo').innerHTML = `run <b>${esc(S.run.id)}</b> · model sha256 ${esc(m.sha256.slice(0, 12))}… · τ<sub>V</sub>=${m.tau_V} τ<sub>I</sub>=${m.tau_I}`;
    fillClasses();
  }
  function fillClasses() {
    const cl = [...new Set(results().map(r => r.java_class))].sort();
    const prev = $('cls').value;
    $('cls').innerHTML = cl.map(c => `<option>${esc(c)}</option>`).join('');
    if (cl.includes(prev)) $('cls').value = prev;
    fillMethods();
  }
  function fillMethods() {
    const ms = [...new Set(results().filter(r => r.java_class === $('cls').value).map(r => r.focal_method))].sort();
    const prev = $('mth').value;
    $('mth').innerHTML = ms.map(c => `<option>${esc(c)}</option>`).join('');
    if (ms.includes(prev)) $('mth').value = prev;
    fillAssertions();
  }
  function fillAssertions() {
    const prev = $('asr').value;
    $('asr').innerHTML = sel().map(r => `<option value="${esc(key(r))}">${esc(r.test_class.split('.').pop())}.${esc(r.test_method)} #${aid(r)} → ${r.action}</option>`).join('');
    if (sel().some(r => key(r) === prev)) $('asr').value = prev;
    show(S.op);
  }

  function codeBlock(src, first, hl) {
    return '<pre class="code">' + src.split('\n').map((l, i) => {
      const n = first + i, h = hl && n >= hl[0] && n <= hl[1];
      return `<span class="${h ? 'hl' : ''}"><span class="ln">${n}</span>${esc(l)}</span>`;
    }).join('\n') + '</pre>';
  }
  async function leftSource() {
    const r = cur(); if (!r) return L('Java source', '<p>No assertion for this method.</p>');
    try {
      const f = await GOA.j(`/api/analysis/source?variant=${$('variant').value}&file=${encodeURIComponent(r.focal_file)}`);
      L(`${r.focal_file} (${$('variant').value})`, codeBlock(f.source, 1, r.focal_lines));
      setTimeout(() => { const h = document.querySelector('#left .hl'); if (h) h.scrollIntoView({block: 'center'}); }, 30);
    } catch (e) { L('Java source', codeBlock(r.method_source, r.focal_lines[0], r.focal_lines)); }
  }
  function assertionCard(r) {
    return `<table class="kv">
      <tr><td>Test</td><td><code>${esc(r.test_class.split('.').pop())}.${esc(r.test_method)}</code> #${aid(r)}</td></tr>
      <tr><td>Assertion</td><td><code>${esc(r.assertion_source)}</code></td></tr>
      <tr><td>Expected / actual</td><td><code>${esc(r.expected)}</code> / <code>${esc(r.actual_expression)}</code></td></tr>
      <tr><td>Requirement</td><td>${esc(r.requirement_id)} — ${esc(r.category)} — ${esc(r.scenario)}</td></tr>
      <tr><td>JUnit under test</td><td>${esc(r.junit_status_under_test)}</td></tr>
      <tr><td>p(valid)</td><td><b>${r.probability_valid.toFixed(4)}</b> (τ<sub>V</sub>=${r.thresholds.tau_V}, τ<sub>I</sub>=${r.thresholds.tau_I}) → ${esc(r.verdict)} → ${badge(r.action)}</td></tr>
      <tr><td>Channel z (text / SOEG / exec)</td><td>${r.channel_decision_values.text} / ${r.channel_decision_values.soeg} / ${r.channel_decision_values.execution}</td></tr>
      <tr><td>Reference (evaluation only)</td><td>${esc(r.ground_truth.label)} (cell ${esc(r.ground_truth.cell)}) — never given to the model</td></tr></table>`;
  }

  async function show(op) {
    S.op = op;
    document.querySelectorAll('#ops button').forEach(b => b.classList.toggle('on', b.dataset.op === op));
    const r = cur();
    if (S.cy) { S.cy.destroy(); S.cy = null; }
    switch (op) {
      case 'source': await leftSource(); R('Selected assertion', r ? assertionCard(r) : ''); break;
      case 'javadoc':
        await leftSource();
        R('Javadoc / requirement text (SOEG input)', `<pre class="code">${esc(r.requirement_text || '(no Javadoc)')}</pre>
          <p class="small">The requirement text is read from the Javadoc of the focal method by the GraphOracle-AI analyzer.</p>`); break;
      case 'tests': {
        const ts = await GOA.j('/api/analysis/tests'); const want = r.test_class.split('.').pop() + '.java';
        const t = ts.find(x => x.file.endsWith(want)) || ts[0];
        L('Candidate tests: ' + t.file, codeBlock(t.source, 1, null));
        R('All candidate test files', '<ul>' + ts.map(x => `<li><code>${esc(x.file)}</code></li>`).join('') + '</ul>' +
          '<p class="small">Hand-written JUnit 4 demonstration oracles (no external generator was run for SmartBank). ' +
          'scenarios.csv holds evaluation metadata and is never given to the model.</p>'); break; }
      case 'assertions':
        await leftSource();
        R(`Assertions extracted for ${$('mth').value}`, `<table class="t"><tr><th>Test</th><th>#</th><th>Assertion</th><th>Expected</th></tr>` +
          sel().map(x => `<tr><td>${esc(x.test_method)}</td><td>${aid(x)}</td><td><code>${esc(x.assertion_source)}</code></td><td>${esc(x.expected)}</td></tr>`).join('') +
          `</table><p class="small">${sel().length} assertion(s) — extracted by goanalyzer during run ${esc(S.run.id)} (one instance per assertion).</p>`); break;
      case 'cfggen': case 'cfg': {
        L(`CFG of ${r.focal_method}`, '<div id="cy"></div><div class="legend"><span><i style="background:#BBF7D0"></i>covered</span><span><i style="background:#FDE68A"></i>partially covered</span><span><i style="background:#FECACA"></i>not covered</span><span><i style="background:#fff;border:1px solid #333"></i>no counter</span><span style="color:#15803D">— TRUE</span><span style="color:#B91C1C">— FALSE</span></div>' +
          '<button id="cfgpng" class="sec">Export PNG</button> <button id="cfgsvg" class="sec">Export SVG</button>');
        S.cy = GOA.graph($('cy'), GOA.cfgElements(r), GOA.cfgStyle);
        const m = r.cfg.metrics || {};
        R(op === 'cfggen' ? 'CFG generation (by the GraphOracle-AI analyzer)' : 'CFG node details',
          `<table class="kv"><tr><td>Nodes / edges</td><td>${r.cfg.nodes.length} / ${r.cfg.edges.length}</td></tr>` +
          Object.entries(m).map(([k, v]) => `<tr><td>${esc(k)}</td><td>${esc(JSON.stringify(v))}</td></tr>`).join('') +
          `<tr><td>Coverage</td><td>JaCoCo line counters of the implementation under test (${esc($('variant').value)})</td></tr></table>
           <p class="small"><b>The CFG is not an input of the frozen SEV</b>; it is shown to inspect branches and paths.</p><div id="nd" class="small">Click a node.</div>`);
        S.cy.on('tap', 'node', e => { const d = e.target.data();
          $('nd').innerHTML = `<b>${esc(d.kind)}</b> lines ${d.start ?? '-'}–${d.end ?? '-'}<br><code>${esc(d.full)}</code><br>coverage: ${esc(d.cov)}`; });
        $('cfgpng').onclick = () => GOA.download(GOA.slug(r.focal_method) + '_cfg.png', S.cy.png({full: true, scale: 2, bg: '#fff'}));
        $('cfgsvg').onclick = () => GOA.download(GOA.slug(r.focal_method) + '_cfg.svg', S.cy.svg({full: true, bg: '#fff'}), true);
        break; }
      case 'soeg':
        L('SOEG of the selected assertion', '<div id="cy"></div><div class="legend"><span style="color:#15803D">— supporting relation</span><span style="color:#B91C1C">— contradicting relation</span></div>');
        S.cy = GOA.graph($('cy'), GOA.soegElements(r), GOA.soegStyle, 'LR');
        R('SOEG feature vector (sg_*)', assertionCard(r) + '<table class="t"><tr><th>feature</th><th>value</th></tr>' +
          Object.entries(r.soeg_features).map(([k, v]) => `<tr${v ? ' style="font-weight:600"' : ''}><td>${esc(k)}</td><td>${v}</td></tr>`).join('') + '</table>');
        break;
      case 'decisions': {
        const rs = results();
        L(`Decisions — ${$('variant').value} under test (${rs.length} assertions)`, '<table class="t"><tr><th>Test #</th><th>JUnit</th><th>p(valid)</th><th>Action</th><th>Ref.</th></tr>' +
          rs.map(x => `<tr><td>${esc(x.test_class.split('.').pop())}.${esc(x.test_method)} #${aid(x)}</td><td>${x.junit_status_under_test}</td><td class="num">${x.probability_valid.toFixed(4)}</td><td>${badge(x.action)}</td><td>${esc(x.ground_truth.label)}</td></tr>`).join('') + '</table>');
        const c = {}; rs.forEach(x => c[x.action] = (c[x.action] || 0) + 1);
        R('Decision counts', Object.entries(c).map(([a, n]) => `<p>${badge(a)} ${n}</p>`).join('') +
          '<p class="small">VALID if p ≥ τ<sub>V</sub>; INVALID if 1−p ≥ τ<sub>I</sub>; otherwise abstention → HUMAN_REVIEW. VALID+FAIL → BUG_FINDING, VALID+PASS → ACCEPT, INVALID → REJECT. HUMAN_REVIEW is never counted as an automatic bug detection.</p>');
        break; }
      case 'metrics': metrics(); break;
      case 'junit': junitPanel(); break;
      case 'run': runPanel(); break;
      case 'export': {
        const b = S.run.base;
        L('Export report', '<ul>' + S.run.files.map(f => `<li><a href="${b}${f}" target="_blank">${esc(f)}</a></li>`).join('') + '</ul>');
        R('Viewers and report', `<p><a href="${b}verification_report.html" target="_blank">verification_report.html</a> (print to PDF from the browser)</p>
          <p><a href="${b}graphoracle_viewer_defective.html" target="_blank">GraphOracle viewer — defective</a> · <a href="${b}graphoracle_viewer_correct.html" target="_blank">correct</a></p>
          <p class="small">Files are written by the engine run; SHA256SUMS.txt lists their checksums.</p>`); break; }
    }
  }
  const pct = v => v === null || v === undefined ? 'N/A' : (typeof v === 'number' ? v.toFixed(3) : esc(v));
  function metrics() {
    const v = $('variant').value, m = S.metrics && S.metrics[v];
    if (!m) { L('Metrics', '<p>execution_metrics.json is not available for this run (recorded package run).</p>'); R('', ''); return; }
    const o = m.sev_operational, f = m.sev_full_coverage, pf = m.pass_fail_baseline, s = m.selective;
    const row = (n, a, b, def) => `<tr><td>${n}</td><td class="num">${pct(a)}</td><td class="num">${pct(b)}</td><td class="small">${def}</td></tr>`;
    L(`Metrics — ${v} under test`, `<p>${m.n_assertions} assertions · ${m.n_valid} valid / ${m.n_invalid} invalid (reference, evaluation only) · ${m.n_bug_revealing_valid} bug-revealing valid oracles</p>
      <table class="t"><tr><th>Metric</th><th>SEV</th><th>Pass/fail</th><th>Definition</th></tr>
      ${row('FAR', o.FAR, pf.FAR, 'invalid oracles accepted / #invalid')}${row('FRR', o.FRR, pf.FRR, 'valid oracles rejected / #valid')}
      ${row('HRR', o.HRR, pf.HRR ?? 0, 'abstentions / n')}${row('J(5,5)', o['J(5,5)'], pf['J(5,5)'], '(5·FA + 5·FR + HR) / n')}
      ${row('Bug-revealing kept', o.bugrev_kept, pf.bugrev_kept, 'valid∧red∧h≠0 / valid∧red')}${row('Auto bug detection', o.auto_bug_det, pf.auto_bug_det ?? 0, 'valid∧red∧h=1 / valid∧red')}
      ${row('MCC', f.MCC_invalid_positive, pf.MCC, 'positive class INVALID, p ≥ 0.5')}${row('AURC', f.AURC, null, 'risk–coverage area')}${row('FAR@0.40', f['FAR@0.40'], null, 'k = round(0.4 n)')}</table>
      <p class="small">Pass/fail baseline: h = 0 if the test is red, else 1; it never abstains and never emits BUG_FINDING (HRR = 0, auto bug detection = 0). N/A: undefined (zero denominator) or not applicable. Small fictional demonstration: values are illustrative, not comparable with the scientific benchmark.</p>`);
    R('Selective prediction and actions', `<table class="kv"><tr><td>Decision coverage</td><td>${pct(s.decision_coverage)}</td></tr><tr><td>HRR</td><td>${pct(s.HRR)}</td></tr><tr><td>Selective risk</td><td>${pct(s.selective_risk)}</td></tr></table>` +
      Object.entries(m.actions).map(([a, n]) => `<p>${badge(a)} ${n}</p>`).join('') +
      `<p class="small">Engine time ${m.bridge_execution_seconds} s · ${m.inference_ms_per_assertion} ms/assertion</p>`);
  }

  let poll = null;
  function jobView(j) {
    if (!j || j.state === 'none') return '<p>No job started yet.</p>';
    return `<table class="kv"><tr><td>Operation</td><td>${esc(j.type)} (${esc(j.variant)})</td></tr><tr><td>Command (predefined)</td><td><code>${esc(j.command)}</code></td></tr>
      <tr><td>State</td><td><b>${esc(j.state)}</b>${j.exit_code !== undefined ? ' · exit ' + j.exit_code : ''}${j.seconds ? ' · ' + j.seconds + ' s' : ''}</td></tr>
      ${j.run_dir ? `<tr><td>Run directory</td><td>${esc(j.run_dir)}</td></tr>` : ''}${j.error ? `<tr><td>Error</td><td>${esc(j.error)}</td></tr>` : ''}</table>
      <div class="log" id="log">${esc((j.log || []).join('\n'))}</div>`;
  }
  async function watch(after) {
    clearInterval(poll);
    const tick = async () => {
      const j = await GOA.j('/api/analysis/jobs/current');
      R('Job', jobView(j) + (j.surefire && j.surefire.cases ? '<table class="t"><tr><th>JUnit test</th><th>Outcome</th><th>Message</th></tr>' +
        j.surefire.cases.map(c => `<tr><td>${esc(c.test)}</td><td>${esc(c.outcome)}</td><td class="small">${esc(c.message)}</td></tr>`).join('') + '</table>' : ''));
      const l = $('log'); if (l) l.scrollTop = l.scrollHeight;
      if (j.state !== 'running') { clearInterval(poll); if (after) after(j); }
    };
    await tick(); poll = setInterval(tick, 1500);
  }
  function junitPanel() {
    L('Run JUnit Tests (predefined operation)', `<p>Runs the regression tests of <code>smartbank-core</code> through the Maven wrapper on the
      <b>${esc($('variant').value)}</b> implementation. Fixed command, no free argument.</p><button id="go">Run JUnit Tests (${esc($('variant').value)})</button>
      <h2>Recorded JUnit status of the candidate oracles</h2><table class="t"><tr><th>Assertion</th><th>JUnit</th></tr>${results().filter(x => x.java_class === $('cls').value).map(x => `<tr><td>${esc(x.test_method)} #${aid(x)}</td><td>${x.junit_status_under_test}</td></tr>`).join('')}</table>`);
    $('go').onclick = async () => { try { await GOA.j('/api/analysis/jobs/junit?variant=' + $('variant').value, {method: 'POST'}); watch(); } catch (e) { alert(e.message); } };
    watch();
  }
  function runPanel() {
    L('Run GraphOracle-AI (predefined operation)', `<p>Starts <code>docker compose run --rm graphoracle</code>: model SHA-256 check, test execution with JaCoCo,
      assertion extraction, CFG extraction, frozen SEV inference and reports for both implementations, in a new directory <code>reports/docker/&lt;run-id&gt;</code>.
      The browser has no access to a shell or to the Docker socket.</p><button id="go">Run GraphOracle-AI</button>`);
    $('go').onclick = async () => { try { await GOA.j('/api/analysis/jobs/graphoracle', {method: 'POST'}); watch(async j => {
      if (j.state === 'succeeded' && j.run_dir) { await loadRuns(j.run_dir.split('/').pop()); setProv(true); show('decisions'); } }); } catch (e) { alert(e.message); } };
    watch();
  }

  $('run').onchange = async () => { setProv(false); await selectRun(); };
  $('variant').onchange = fillClasses; $('cls').onchange = fillMethods; $('mth').onchange = fillAssertions;
  $('asr').onchange = () => show(S.op);
  document.querySelectorAll('#ops button').forEach(b => b.onclick = () => show(b.dataset.op));
  const q = new URLSearchParams(location.search);
  loadRuns(q.get('run')).then(() => { if (q.get('op')) show(q.get('op')); });
})();
