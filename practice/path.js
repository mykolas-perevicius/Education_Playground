const sets = sqlMode ? ['Read the customer list', 'Summarize visits', 'Connect the tables', 'Change and inspect'] : ['First outputs', 'Rules and patterns', 'Words and lists', 'Loops and fixes', 'Data and files', 'Objects and charts'];
const setIndex = i => Math.floor(i / 5);

function buildPath() {
  const groups = sets.map((name, i) => {
    const panel = document.createElement('details');
    const heading = document.createElement('summary');
    heading.textContent = (i + 1) + '. ' + name;
    panel.append(heading);
    $('#list').append(panel);
    const options = document.createElement('optgroup');
    options.label = heading.textContent;
    $('#choose').append(options);
    return {panel, options};
  });
  exercises.forEach(({id, title}, i) => {
    const {panel, options} = groups[setIndex(i)];
    const link = document.createElement('a');
    link.href = '#' + id;
    link.id = id;
    link.append(document.createElement('span'), title);
    panel.append(link);
    options.append(new Option(title, id));
  });
  if (sqlMode) return;
  $('#quiz').onsubmit = event => {
    event.preventDefault();
    const data = new FormData(event.target);
    const answers = ['8', 'red', 'return'];
    const score = [...data.values()].filter((v, i) => answers[i] === v).length;
    const set = [0, 2, 3, 4][score];
    $('#suggestion').textContent = score + ' of 3 correct. Try set ' + (set + 1) + ' or choose any exercise below.';
    $('#jump').hidden = false;
    $('#jump').textContent = 'Start ' + sets[set];
    $('#jump').onclick = () => {
      $('#placement').open = false;
      navigate(set * 5);
    };
  };
}

function showSet(i, exercise) {
  const current = setIndex(i);
  document.querySelectorAll('#list details').forEach((panel, n) => panel.open = n === current);
  $('#setName').textContent = 'Set ' + (current + 1) + ' · ' + sets[current] + ' · ' + (i % 5 + 1) + ' of 5';
  const next = exercises[i + 1];
  $('#next').textContent = !next ? 'Review path ↑' :
    setIndex(i + 1) !== current ? 'Next set: ' + sets[current + 1] + ' →' : 'Next: ' + next.title + ' →';
  if (sqlMode) return showShop(i, exercise);
  $('#data').hidden = !exercise.rows;
  const body = $('#data tbody');
  body.replaceChildren();
  for (const row of exercise.rows || []) {
    const tr = body.insertRow();
    for (const value of row) tr.insertCell().textContent = value;
  }
}

function drawChart(values) {
  const plot = $('#plot div');
  plot.replaceChildren();
  const rows = exercises[index].rows;
  if (!values || !rows || values.length !== rows.length) return;
  $('#plot').hidden = false;
  rows.forEach(([label], i) => {
    const bar = document.createElement('meter');
    bar.setAttribute('aria-label', label + ' visits');
    bar.max = Math.max(1, ...values);
    bar.value = values[i];
    const row = document.createElement('div');
    row.append(label, bar, String(values[i]));
    plot.append(row);
  });
}

// Compare observable values. No particular spelling of the Python source is required.
function matches(actual, expected, id) {
  if (id === 'trim') return actual === expected;
  const text = actual.trim();
  if (/^\d+$/.test(expected) && id !== 'binary') {
    return /^[+-]?(?:\d+\.?\d*|\.\d+)(?:e[+-]?\d+)?$/i.test(text) && Number(text) === Number(expected);
  }
  return text === expected;
}

function markError(data) {
  editor.setAttribute('aria-invalid', 'true');
  editor.setAttribute('aria-errormessage', 'feedback');
  lineNumbers();
  const line = Math.min(data.line, editor.value.split('\n').length);
  editor.scrollTop = Math.max(0, line - 3) * parseFloat(getComputedStyle(editor).lineHeight);
  const jump = $('#errorLine');
  jump.hidden = false;
  jump.textContent = 'Go to line ' + line;
  jump.onclick = () => {
    const lines = editor.value.split('\n');
    const start = lines.slice(0, line - 1).reduce((n, text) => n + text.length + 1, 0);
    editor.focus();
    editor.setSelectionRange(start, start + lines[line - 1].length);
  };
  say(data.error + ' — ' + data.help, 'error');
}
