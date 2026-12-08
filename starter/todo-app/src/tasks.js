const tasks = [
  { id: 'T1', title: 'Gửi báo cáo tuần', due: '2026-12-06', done: false },
  { id: 'T2', title: 'Họp nhóm', due: '2026-12-07', done: false },
  { id: 'T3', title: 'Duyệt giao diện', due: '2026-12-06', done: true },
];
function markDone(list, id) {
  return list.map(t => (t.id === id ? { ...t, done: true } : t));
}

function addTask(list, title, due) {
  if (typeof title !== 'string' || title.trim() === '') {
    throw new Error('Tiêu đề phải là chuỗi khác rỗng');
  }

  const cleanTitle = title.trim();

  if (cleanTitle.length > 60) {
    throw new Error('Tiêu đề tối đa 60 ký tự');
  }

  if (due !== null) {
    if (
      typeof due !== 'string' ||
      !/^\d{4}-\d{2}-\d{2}$/.test(due)
    ) {
      throw new Error('Hạn phải là null hoặc ngày có thật dạng YYYY-MM-DD');
    }

    const [year, month, day] = due.split('-').map(Number);
    const leapYear =
      year % 400 === 0 ||
      (year % 4 === 0 && year % 100 !== 0);
    const daysInMonth = [
      31,
      leapYear ? 29 : 28,
      31,
      30,
      31,
      30,
      31,
      31,
      30,
      31,
      30,
      31
    ];

    if (
      year < 1 ||
      month < 1 ||
      month > 12 ||
      day < 1 ||
      day > daysInMonth[month - 1]
    ) {
      throw new Error('Hạn phải là null hoặc ngày có thật dạng YYYY-MM-DD');
    }
  }

  const maxId = list.reduce((max, task) => {
    const match = /^T(\d+)$/.exec(task.id);
    if (match) {
      return Math.max(max, Number(match[1]));
    }
    return max;
  }, 0);

  const newTask = {
    id: `T${maxId + 1}`,
    title: cleanTitle,
    due,
    done: false
  };

  return [...list, newTask];
}

module.exports = { tasks, markDone, addTask };
