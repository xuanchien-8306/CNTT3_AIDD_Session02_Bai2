// tao_repo.js - dựng repo todo-app của bài tổng hợp tại lớp Session 02 (AIDD).
// Repo gồm hai commit của Nam (tác giả, ngày giờ cố định nên mã commit luôn giống nhau)
// và các thay đổi chưa commit mà agent để lại sau lần giao việc "thêm việc mới".
//
// Chạy trong thư mục starter:   node tao_repo.js            (dựng starter/todo-app)
// Dựng lại từ đầu:              node tao_repo.js --lam-lai  (mất mọi thay đổi trong todo-app)
// Dựng ở thư mục khác:          node tao_repo.js --dich <thư mục> [--lam-lai]
'use strict';
const fs = require('fs');
const path = require('path');
const { spawnSync } = require('child_process');

// Ứng dụng Todo của nhóm chị Linh sau Lesson 03 (chép từ _ma_nguon/S01L04/todo-app).
const PACKAGE_JSON = `{
  "name": "todo-app",
  "scripts": { "test": "node --test" }
}
`;
const APP_JS = `const { tasks } = require('./tasks');
const { renderTitle } = require('./render');
console.log(renderTitle(tasks, new Date()));
`;
const FILTERS_JS = `function todayLocal(now) {
  const y = now.getFullYear();
  const m = String(now.getMonth() + 1).padStart(2, '0');
  const d = String(now.getDate()).padStart(2, '0');
  return \`\${y}-\${m}-\${d}\`;
}
function overdue(tasks, now) {
  const today = todayLocal(now);
  return tasks.filter(t => !t.done && t.due < today);
}
module.exports = { todayLocal, overdue };
`;
const RENDER_JS = `const { overdue } = require('./filters');
function renderTitle(tasks, now) {
  const n = overdue(tasks, now).length;
  return \`Việc của nhóm · \${n} quá hạn\`;
}
module.exports = { renderTitle };
`;
const TASK_DATA = `const tasks = [
  { id: 'T1', title: 'Gửi báo cáo tuần', due: '2026-12-06', done: false },
  { id: 'T2', title: 'Họp nhóm', due: '2026-12-07', done: false },
  { id: 'T3', title: 'Duyệt giao diện', due: '2026-12-06', done: true },
];
`;
const MARK_DONE = `function markDone(list, id) {
  return list.map(t => (t.id === id ? { ...t, done: true } : t));
}
`;
const TASKS_JS_1 = TASK_DATA + 'module.exports = { tasks };\n';
const TASKS_JS_2 = TASK_DATA + MARK_DONE + 'module.exports = { tasks, markDone };\n';
const FILTERS_TEST = `const test = require('node:test');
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
`;
const RENDER_TEST = `const test = require('node:test');
const assert = require('node:assert');
const { tasks } = require('../src/tasks');
const { renderTitle } = require('../src/render');
test('tiêu đề đếm việc quá hạn lúc 09:00 ngày 07/12', () => {
  assert.strictEqual(renderTitle(tasks, new Date(2026, 11, 7, 9, 0)), 'Việc của nhóm · 1 quá hạn');
});
`;
const TASKS_TEST_2 = `const test = require('node:test');
const assert = require('node:assert');
const { tasks, markDone } = require('../src/tasks');
test('đánh dấu T2 đã xong, không đổi danh sách gốc', () => {
  const after = markDone(tasks, 'T2');
  assert.strictEqual(after.find(t => t.id === 'T2').done, true);
  assert.strictEqual(tasks.find(t => t.id === 'T2').done, false);
});
`;

// Những gì agent để lại (chưa commit) sau yêu cầu của Nam.
const AGENT = {
  'src/tasks.js': TASK_DATA + MARK_DONE + `function addTask(list, title, due) {
  const task = { id: 'T' + (list.length + 1), title: title, due: due, done: false };
  list.push(task);
  return list;
}
module.exports = { tasks, markDone, addTask };
`,
  'test/tasks.test.js': TASKS_TEST_2.replace('{ tasks, markDone }', '{ tasks, markDone, addTask }') +
`test('thêm việc mới vào cuối danh sách', () => {
  const after = addTask(tasks, 'Chuẩn bị demo', '2026-12-10');
  assert.strictEqual(after.length, 4);
  assert.strictEqual(after[3].id, 'T4');
});
`,
  'src/render.js': RENDER_JS.replace('Việc của nhóm · ${n} quá hạn', 'Việc của nhóm · ${tasks.length} việc · ${n} quá hạn'),
  'package.json': PACKAGE_JSON.replace('"node --test"', '"node --test test/tasks.test.js"'),
};

const COMMITS = [
  { thongDiep: 'Khởi tạo ứng dụng Todo: lọc việc quá hạn, tiêu đề (3/3 test)', ngay: '2026-12-08T08:30:00+07:00',
    tep: { 'package.json': PACKAGE_JSON, 'src/app.js': APP_JS, 'src/filters.js': FILTERS_JS, 'src/render.js': RENDER_JS,
      'src/tasks.js': TASKS_JS_1, 'test/filters.test.js': FILTERS_TEST, 'test/render.test.js': RENDER_TEST } },
  { thongDiep: 'Thêm hàm đánh dấu việc đã xong (4/4 test)', ngay: '2026-12-08T09:10:00+07:00',
    tep: { 'src/tasks.js': TASKS_JS_2, 'test/tasks.test.js': TASKS_TEST_2 } },
];

function git(thuMuc, thamSo, ngay) {
  const env = { ...process.env, GIT_AUTHOR_NAME: 'Nam', GIT_AUTHOR_EMAIL: 'nam@example.com',
    GIT_COMMITTER_NAME: 'Nam', GIT_COMMITTER_EMAIL: 'nam@example.com', GIT_CONFIG_NOSYSTEM: '1' };
  if (ngay) { env.GIT_AUTHOR_DATE = ngay; env.GIT_COMMITTER_DATE = ngay; }
  // Tắt ký commit cho riêng hai commit dựng sẵn, để mã commit giống nhau trên mọi máy.
  const r = spawnSync('git', ['-c', 'commit.gpgsign=false', ...thamSo], { cwd: thuMuc, env, encoding: 'utf8' });
  if (r.status !== 0) throw new Error(`git ${thamSo.join(' ')}: ${r.stderr}`);
  return r.stdout;
}

function ghi(thuMuc, tep, noiDung) {
  const dich = path.join(thuMuc, tep);
  fs.mkdirSync(path.dirname(dich), { recursive: true });
  fs.writeFileSync(dich, noiDung);
}

function main() {
  const i = process.argv.indexOf('--dich');
  const thuMuc = i > 0 ? path.resolve(process.argv[i + 1]) : path.join(__dirname, 'todo-app');
  if (fs.existsSync(thuMuc)) {
    if (!process.argv.includes('--lam-lai')) {
      console.log(`Thư mục ${thuMuc} đã có. Muốn dựng lại từ đầu (mất mọi thay đổi trong đó) thì chạy thêm --lam-lai.`);
      process.exit(1);
    }
    fs.rmSync(thuMuc, { recursive: true, force: true });
  }
  fs.mkdirSync(thuMuc, { recursive: true });
  git(thuMuc, ['init', '-q', '-b', 'main']);
  git(thuMuc, ['config', 'core.autocrlf', 'false']);
  for (const c of COMMITS) {
    for (const [tep, noiDung] of Object.entries(c.tep)) ghi(thuMuc, tep, noiDung);
    git(thuMuc, ['add', '.']);
    git(thuMuc, ['commit', '-q', '-m', c.thongDiep], c.ngay);
  }
  for (const [tep, noiDung] of Object.entries(AGENT)) ghi(thuMuc, tep, noiDung);
  console.log(`Đã dựng repo ${path.basename(thuMuc)}:`);
  console.log(git(thuMuc, ['log', '--oneline']).trimEnd());
  console.log(git(thuMuc, ['status', '--short']).trimEnd());
}

if (require.main === module) main();
module.exports = { AGENT, COMMITS };
