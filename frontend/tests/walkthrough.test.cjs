const { test } = require('node:test');
const assert = require('node:assert/strict');
const { readFile } = require('node:fs/promises');
const { JSDOM } = require('jsdom');
const path = require('node:path');

// Load the shipped page and its declared script. jsdom supplies DOM/File APIs;
// only downloads are captured because jsdom does not implement blob navigation.
async function openWalkthrough(t) {
  const htmlPath = path.join(__dirname, '..', 'index.html');
  const dom = new JSDOM(await readFile(htmlPath, 'utf8'), {
    url: 'https://walkthrough.invalid/', runScripts: 'outside-only',
  });
  t.after(() => dom.window.close());
  const { window } = dom;
  window.structuredClone = structuredClone;
  let download;
  window.URL.createObjectURL = blob => { download = blob; return 'blob:captured'; };
  window.URL.revokeObjectURL = () => {};
  window.HTMLAnchorElement.prototype.click = () => {};
  const script = window.document.querySelector('script[src]').getAttribute('src');
  window.eval(await readFile(path.join(path.dirname(htmlPath), script), 'utf8'));
  const element = id => window.document.getElementById(id);
  async function exported() {
    element('export').click();
    return JSON.parse(await new Promise((resolve, reject) => {
      const reader = new window.FileReader();
      reader.onload = () => resolve(reader.result);
      reader.onerror = () => reject(reader.error);
      reader.readAsText(download);
    }));
  }
  async function importText(text) {
    const file = new window.File([text], 'report.json', { type: 'application/json' });
    // File.text is absent in this jsdom release; retain its real File size/name.
    file.text = async () => text;
    Object.defineProperty(element('file'), 'files', { configurable: true, value: [file] });
    await element('file').onchange({ target: element('file') });
  }
  return { window, element, exported, importText };
}

test('viewer navigates the shipped ticket, proposed plan and results', async t => {
  const { window, element } = await openWalkthrough(t);
  assert.equal(element('ticket').hidden, false);
  assert.equal(element('back').disabled, true);
  element('next').click();
  assert.equal(element('plan').hidden, false);
  assert.equal(element('ticket').hidden, true);
  assert.match(element('subtasks').textContent, /Depends on:/);
  assert.equal(window.document.querySelector('[aria-current="step"]').textContent, 'Proposed plan');
  element('next').click();
  assert.equal(element('results').hidden, false);
  assert.equal(element('next').disabled, true);
  assert.match(element('outcome').textContent, /Illustrative outcome: incomplete/);
  element('back').click();
  assert.equal(element('plan').hidden, false);
  window.document.querySelector('[data-step="0"]').click();
  assert.equal(element('ticket').hidden, false);
});

test('saved reports round-trip with zero spend, unknown tokens and literal markup', async t => {
  const { window, element, exported, importText } = await openWalkthrough(t);
  const report = {
    ...await exported(), kind: 'saved', ticket: 'Saved request',
    outcome: 'success', tokens: null, runtimeSeconds: 12, apiSpendUsd: 0,
    source: 'Synthetic test report, not project evidence',
    evidence: ['<img src=x onerror="window.injected=true">'],
    subtasks: [],
  };
  await importText(JSON.stringify(report));
  assert.match(element('provenance').textContent, /SAVED ARTIFACT/);
  assert.equal(element('request').value, 'Saved request');
  assert.equal(element('outcome').textContent, 'Reported outcome: success');
  assert.deepEqual(Array.from(element('metrics').querySelectorAll('b'), b => b.textContent), ['Unknown', '12', '0', 'Unknown']);
  assert.equal(element('evidence').textContent, report.evidence[0]);
  assert.equal(element('evidence').children.length, 0);
  assert.equal(window.injected, undefined);
  assert.equal(element('subtasks').children.length, 0);
  assert.deepEqual(await exported(), report);
});

test('invalid imports preserve the displayed report and allow a later valid import', async t => {
  const { element, exported, importText } = await openWalkthrough(t);
  const original = await exported();
  for (const invalid of [
    '{bad json',
    JSON.stringify({ ...original, tokens: -1 }),
    JSON.stringify({ ...original, tokens: 1.5 }),
    JSON.stringify({ ...original, runtimeSeconds: '12' }),
    JSON.stringify({ ...original, apiSpendUsd: -1 }),
    JSON.stringify({ ...original, evidence: [] }),
    JSON.stringify({ ...original, outcome: 'finished' }),
    ' '.repeat(200001),
  ]) {
    await importText(invalid);
    assert.match(element('error').textContent, /Artifact not loaded:/);
    assert.deepEqual(await exported(), original);
  }
  await importText(JSON.stringify({ ...original, outcome: 'awaiting-input' }));
  assert.equal(element('error').textContent, '');
  assert.match(element('outcome').textContent, /awaiting-input/);
});

test('edited exports lose saved evidence status even when warning copy changes', async t => {
  const { window, element, exported, importText } = await openWalkthrough(t);
  const saved = { ...await exported(), kind: 'saved', source: 'Original saved source' };
  await importText(JSON.stringify(saved));
  element('request').value = 'Different coding request';
  element('request').dispatchEvent(new window.Event('input', { bubbles: true }));
  assert.match(element('provenance').textContent, /EDITED PRESENTATION DRAFT/);
  element('provenance').textContent = 'Translated warning';
  const draft = await exported();
  assert.equal(draft.kind, 'illustrative');
  assert.equal(draft.ticket, 'Different coding request');
  assert.match(draft.source, /Original saved source/);
  // Loading a report resets edit state; reset restores the bundled scenario.
  await importText(JSON.stringify(saved));
  assert.equal((await exported()).kind, 'saved');
  element('repository').value = 'edited/repository';
  element('repository').dispatchEvent(new window.Event('input'));
  assert.equal((await exported()).kind, 'illustrative');
  element('sample').click();
  assert.match(element('provenance').textContent, /ILLUSTRATIVE SAMPLE/);
  assert.equal((await exported()).repository, 'sample/config-loader (fictional fixture)');
  assert.equal(element('ticket').hidden, false);
});
