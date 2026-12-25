'use strict';
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');

const defaults = {
  tax: 'snr', legalForm: 'too', cost: '1000000', mk: '25', bid: '1', ctr: '3',
  fee: '2', minFee: '1000', snrRate: '4', incomeRate: '20', vatRate: '16',
  inputVat: '0', q: '', fc: '', ft: '', ff: '', fl: '', fs: '', so: ''
};
const ids = Object.keys(defaults).concat([
  'snrFields', 'generalFields', 'vatFields', 'res', 'go', 'plist', 'empty', 'cnt', 'srcs'
]);
const elements = {};
for (const id of ids) {
  const listeners = {};
  elements[id] = {
    id, value: defaults[id] ?? '', hidden: false, innerHTML: '', textContent: '',
    addEventListener(type, callback) { listeners[type] = callback; },
    dispatch(type) { if (listeners[type]) listeners[type](); }
  };
}
const document = { getElementById(id) { return elements[id] || null; } };
vm.runInNewContext(fs.readFileSync('static/js/main.js', 'utf8'), {
  document, console, Intl, Number, Math
});

assert.match(elements.cnt.textContent, /39 из 39/);
assert.equal(elements.empty.hidden, true);
assert.ok(elements.plist.innerHTML.length > 10000);

elements.q.value = 'государственные закупки';
elements.q.dispatch('input');
assert.ok(!elements.cnt.textContent.includes('39 из 39'));
assert.ok(elements.plist.innerHTML.includes('Государственные закупки'));

elements.q.value = '';
elements.fc.value = '1';
elements.fc.dispatch('change');
assert.ok(elements.cnt.textContent.includes('из 39'));
assert.ok(elements.plist.innerHTML.length > 0);

elements.fc.value = '';
elements.fc.dispatch('change');
assert.match(elements.cnt.textContent, /39 из 39/);
console.log('PASS: catalog renders 39 records; search and category filters work.');
