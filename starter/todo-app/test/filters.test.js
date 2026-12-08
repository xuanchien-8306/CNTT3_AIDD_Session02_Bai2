const test = require('node:test');
const assert = require('node:assert');
const { tasks } = require('../src/tasks');
const { overdue } = require('../src/filters');
const ids = r => r.map(t => t.id).join(',');
test('09:00 ngày 07/12: chỉ T1 quá hạn', () => {
  assert.strictEqual(ids(overdue(tasks, new Date(2026, 11, 7, 9, 0))), 'T1');
});
test('06:30 ngày 08/12: T1 và T2 quá hạn', () => {
  assert.strictEqual(ids(overdue(tasks, new Date(2026, 11, 8, 6, 30))), 'T1,T2');
});
