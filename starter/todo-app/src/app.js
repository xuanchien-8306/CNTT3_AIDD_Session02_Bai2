const { tasks } = require('./tasks');
const { renderTitle } = require('./render');
console.log(renderTitle(tasks, new Date()));
