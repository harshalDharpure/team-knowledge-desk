const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');

class Element {
  constructor(value='') { this.value=value; this.listeners={}; this.children=[]; this.textContent=''; this.hidden=false; }
  addEventListener(name, callback) { this.listeners[name]=callback; }
  append(...elements) { this.children.push(...elements); }
  replaceChildren(...elements) { this.children=elements; }
}

test('changing identity clears results and ignores an earlier in-flight response', async () => {
  const elements = {'#search-form':new Element(), '#message':new Element(), '#sources':new Element(), '#answer-panel':new Element(), '#profile':new Element('north-manager'), '#query':new Element('training budget'), '#answer':new Element(), '#answer-text':new Element()};
  let finish;
  const fetch = () => new Promise(resolve => { finish=resolve; });
  const document = {querySelector: selector => elements[selector], createElement: () => new Element()};
  vm.runInNewContext(fs.readFileSync('app.js','utf8'), {document,fetch});
  const pending = elements['#search-form'].listeners.submit({preventDefault(){}});
  elements['#profile'].value='north-employee';
  elements['#profile'].listeners.change();
  finish({ok:true,json:async()=>({sources:[{id:'FIN-01',title:'Budget',excerpt:'synthetic'}]})});
  await pending;
  assert.equal(elements['#sources'].children.length, 0);
  assert.match(elements['#message'].textContent, /Run a new search/);
  assert.equal(elements['#answer-panel'].hidden, true);
});
