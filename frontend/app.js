/* This is a presentation adapter, not the application run schema or a runner. */
const sample = {
  version: 1, kind: 'illustrative', title: 'Configuration fallback',
  ticket: 'Let the Python configuration loader accept a missing optional timeout. Preserve explicit values and reject invalid input.',
  repository: 'sample/config-loader (fictional fixture)',
  clarity: 'Needs an assumption: what timeout should an omitted value use?',
  difficulty: 'Unknown until repository inspection; ticket length is not a difficulty score.',
  assumptions: ['Illustrative assumption: omitted timeout uses the existing documented default.', 'Explicit zero is preserved if the existing public contract allows it.'],
  subtasks: [
    {name: 'Inspect the existing contract', dependsOn: 'None', completion: 'Identify defaults, validation rules and existing Development tests.', model: 'Eligible local candidate A (placeholder)', reason: 'Proposed inspection assignment; eligibility and capability are unverified.'},
    {name: 'Implement fallback and preserve behavior', dependsOn: 'Inspect the existing contract', completion: 'Handle omitted timeout, preserve explicit values, run Development tests.', model: 'Eligible local candidate B (placeholder)', reason: 'Proposed implementation assignment; no capability ranking claimed.'}
  ],
  selection: 'Candidate A (placeholder), chosen once for the whole task in this illustrative initial-prototype scenario. Exact local models and scorer remain feasibility work.',
  outcome: 'incomplete', summary: 'Illustrative incomplete outcome: execution has not occurred. This walkthrough supplies no pilot evidence.',
  verification: 'Not run. Acceptance checks are withheld from the solving agent; independent verification is required before claiming success.',
  change: 'No patch produced. Next evidence needed: a frozen task, verified local setup, saved run and independent verification.',
  tokens: null, runtimeSeconds: null, apiSpendUsd: null,
  source: 'Bundled illustrative scenario for issue #8; not an experiment.',
  evidence: ['No completed pilot evidence is supplied by this sample.']
};
let artifact = structuredClone(sample), step = 0, edited = false;
const $ = id => document.getElementById(id);
function showStep(value) {
  step = value;
  ['ticket', 'plan', 'results'].forEach((id, i) => { $(id).hidden = i !== step; });
  document.querySelectorAll('[data-step]').forEach((button, i) => {
    if (i === step) button.setAttribute('aria-current', 'step');
    else button.removeAttribute('aria-current');
  });
  $('back').disabled = step === 0; $('next').disabled = step === 2;
  $('position').textContent = `${step + 1} of 3`;
}
function text(id, value) { $(id).textContent = value; }
function render() {
  edited = false;
  text('provenance', artifact.kind === 'illustrative' ? 'ILLUSTRATIVE SAMPLE · No model calls or measured results.' : 'SAVED ARTIFACT · Reporter-supplied data, not independently authenticated by this viewer.');
  $('request').value = artifact.ticket; $('repository').value = artifact.repository;
  ['clarity', 'difficulty', 'selection', 'summary', 'verification', 'change', 'source'].forEach(id => text(id, artifact[id]));
  $('assumptions').replaceChildren(...artifact.assumptions.map(value => { const li = document.createElement('li'); li.textContent = value; return li; }));
  $('subtasks').replaceChildren(...artifact.subtasks.map(task => {
    const article = document.createElement('article'); article.className = 'subtask';
    const heading = document.createElement('h3'); heading.textContent = task.name; article.append(heading);
    for (const [label, value] of [['Depends on', task.dependsOn], ['Complete when', task.completion], ['Proposed model', task.model], ['Assignment reason', task.reason]]) {
      const p = document.createElement('p'), strong = document.createElement('strong'); strong.textContent = `${label}: `; p.append(strong, value); article.append(p);
    }
    return article;
  }));
  text('outcome', `${artifact.kind === 'illustrative' ? 'Illustrative' : 'Reported'} outcome: ${artifact.outcome}`);
  text('evidence', artifact.evidence.join('\n'));
  $('metrics').replaceChildren(...[['Total tokens', artifact.tokens], ['Runtime (seconds)', artifact.runtimeSeconds], ['API spend (USD)', artifact.apiSpendUsd], ['Savings', null]].map(([label, value]) => {
    const div = document.createElement('div'); div.className = 'metric';
    const b = document.createElement('b'), span = document.createElement('span'); b.textContent = value === null ? 'Unknown' : String(value); span.textContent = label; div.append(b, span); return div;
  }));
  showStep(0);
}
function validate(data) {
  const string = value => typeof value === 'string' && value.trim().length > 0 && value.length <= 20000;
  const strings = value => Array.isArray(value) && value.length <= 100 && value.every(string);
  if (!data || data.version !== 1 || !['illustrative', 'saved'].includes(data.kind)) throw Error('Expected version 1 and kind illustrative or saved.');
  for (const key of ['title','ticket','repository','clarity','difficulty','selection','summary','verification','change','source']) if (!string(data[key])) throw Error(`Missing or invalid text: ${key}`);
  if (!['success', 'incomplete', 'awaiting-input', 'error'].includes(data.outcome)) throw Error('Invalid outcome.');
  if (!strings(data.assumptions) || !strings(data.evidence) || data.evidence.length === 0) throw Error('Expected assumptions and nonempty evidence arrays.');
  if (!Array.isArray(data.subtasks) || data.subtasks.length > 30 || !data.subtasks.every(task => task && ['name','dependsOn','completion','model','reason'].every(key => string(task[key])))) throw Error('Invalid proposed Subtasks. Use an empty array when planning is bypassed.');
  for (const key of ['tokens','runtimeSeconds','apiSpendUsd']) if (data[key] !== null && (typeof data[key] !== 'number' || !Number.isFinite(data[key]) || data[key] < 0)) throw Error(`Expected a nonnegative number or null: ${key}`);
  if (data.tokens !== null && !Number.isInteger(data.tokens)) throw Error('Tokens must be a whole number or null.');
  return data;
}
document.querySelectorAll('[data-step]').forEach(button => button.onclick = () => showStep(Number(button.dataset.step)));
$('back').onclick = () => showStep(step - 1); $('next').onclick = () => showStep(step + 1);
$('sample').onclick = () => { artifact = structuredClone(sample); text('error', ''); render(); };
$('print').onclick = () => window.print();
for (const [id, key] of [['request','ticket'], ['repository','repository']]) $(id).oninput = () => {
  artifact[key] = $(id).value;
  edited = true;
  text('provenance', 'EDITED PRESENTATION DRAFT · Plan and results still describe the original artifact, not these edits.');
};
$('export').onclick = () => {
  // Edited inputs cannot silently retain the saved artifact's evidence status.
  const draft = structuredClone(artifact);
  if (edited) { draft.kind = 'illustrative'; draft.source = `Edited presentation draft. Original source: ${artifact.source}`; }
  const url = URL.createObjectURL(new Blob([JSON.stringify(draft, null, 2)], {type:'application/json'}));
  const a = document.createElement('a'); a.href = url; a.download = 'diffirouter-walkthrough.json'; a.click(); setTimeout(() => URL.revokeObjectURL(url), 1000);
};
$('file').onchange = async event => {
  const file = event.target.files[0]; if (!file) return;
  try {
    if (file.size > 200000) throw Error('File exceeds the 200 KB presentation limit.');
    const next = validate(JSON.parse(await file.text())); artifact = next; render(); text('error', '');
  } catch (error) { text('error', `Artifact not loaded: ${error.message}. The previous artifact is still displayed.`); }
  event.target.value = '';
};
render();
