const test = require('node:test');
const assert = require('node:assert');
const { tasks, markDone, addTask } = require('../src/tasks');
test('đánh dấu T2 đã xong, không đổi danh sách gốc', () => {
  const after = markDone(tasks, 'T2');
  assert.strictEqual(after.find(t => t.id === 'T2').done, true);
  assert.strictEqual(tasks.find(t => t.id === 'T2').done, false);
});
test('thêm việc mới vào cuối danh sách', () => {
  const after = addTask(tasks, 'Chuẩn bị demo', '2026-12-10');
  assert.strictEqual(after.length, 4);
  assert.strictEqual(after[3].id, 'T4');
});
