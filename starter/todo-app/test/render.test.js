const test = require('node:test');
const assert = require('node:assert');
const { tasks } = require('../src/tasks');
const { renderTitle } = require('../src/render');
test('tiêu đề đếm việc quá hạn lúc 09:00 ngày 07/12', () => {
  assert.strictEqual(renderTitle(tasks, new Date(2026, 11, 7, 9, 0)), 'Việc của nhóm · 1 quá hạn');
});
