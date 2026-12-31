'use strict';
const $ = selector => document.querySelector(selector);
const editor = $('#editor');
const key = language.toLowerCase() + '-practice-v1';
const drafts = new Map();
let progress = {};
let index = 0;
let worker;
let running = false;
let generation = 0;
let timer;
let result;

function storageWarning() {
  $('#storageNote').textContent = 'Storage unavailable. Export before leaving.';
}
function readProgress() {
  try {
    return JSON.parse(localStorage.getItem(key)) || {};
  } catch {
    storageWarning();
    return progress;
  }
}
progress = readProgress();
window.addEventListener('storage', event => {
  if (event.key !== key && event.key !== null) return;
  progress = readProgress();
  updateProgress();
});

const number = i => String(i + 1).padStart(2, '0');
if (sqlMode) setupSql();
buildPath();

function updateProgress() {
  const completed = exercises.filter(e => progress[e.id] === 'complete').length;
  $('#count').textContent = completed + ' of ' + exercises.length + ' done';
  $('progress').value = completed;
  exercises.forEach(({id, title}, i) => {
    const done = progress[id] === 'complete';
    const link = $('#' + id);
    const label = number(i) + '  ' + title + (done ? ' (complete)' : '');
    link.setAttribute('aria-label', label);
    link.firstChild.textContent = done ? '✓' : number(i);
    link.firstChild.classList.toggle('done', done);
    if (i === index) link.setAttribute('aria-current', 'step');
    else link.removeAttribute('aria-current');
    $('#choose').options[i].textContent = label;
  });
  $('#answer').hidden = !progress[exercises[index].id];
  $('#locked').hidden = !$('#answer').hidden;
  $('#answer pre').textContent = $('#answer').hidden ? '' : exercises[index].solution;
  if ($('#answer').hidden) $('#answer').open = false;
}

function save(state) {
  const id = exercises[index].id;
  // Read again even when the other tab's storage event is still queued.
  progress = readProgress();
  if (progress[id] !== 'complete') progress[id] = state;
  try {
    localStorage.setItem(key, JSON.stringify(progress));
  } catch {
    storageWarning();
  }
  updateProgress();
}

function say(message, tone = '') {
  $('#feedback').className = tone;
  $('#feedback').textContent = message;
}

function lineNumbers() {
  if (sqlMode) return;
  const lines = $('#lines');
  lines.style.height = editor.clientHeight + 'px';
  const count = editor.value.split('\n').length;
  const marked = result?.error ? Math.min(result.line, count) : 0;
  lines.replaceChildren();
  for (let n = 1; n <= count; n++) {
    const label = document.createElement(n === marked ? 'mark' : 'span');
    label.textContent = n;
    lines.append(label, '\n');
  }
  lines.scrollTop = editor.scrollTop;
}
new ResizeObserver(lineNumbers).observe(editor);
editor.onscroll = () => { $('#lines').scrollTop = editor.scrollTop; };

function invalidate() {
  result = null;
  editor.removeAttribute('aria-invalid');
  editor.removeAttribute('aria-errormessage');
  $('#errorLine').hidden = $('#plot').hidden = true;
  $('#results').replaceChildren();
  $('#output').hidden = true;
  $('#output').textContent = '';
  say('Press Run to see your output.');
  lineNumbers();
}

function showExercise(focus = true) {
  if (running) stop();
  const selected = exercises.findIndex(e => '#' + e.id === location.hash);
  index = Math.max(0, selected);
  const exercise = exercises[index];

  showSet(index, exercise);
  $('#choose').value = exercise.id;
  $('#step').textContent = 'Exercise ' + number(index) + ' / ' + exercises.length;
  if (!sqlMode) {
    const [track, lesson] = exercise.lesson.split('/');
    $('#lesson').href = '../' + exercise.lesson + '.html#practice-' + exercise.id;
    $('#lesson').textContent = '← ' + (track === 'easy' ? 'Easy ' : 'Medium ') + lesson.slice(0, 2);
  }
  $('#title').textContent = exercise.title;
  document.title = exercise.title + ' · ' + $('h1').textContent;
  $('#goal').textContent = exercise.goal;
  editor.value = drafts.get(exercise.id) ?? exercise.starter;
  $('#hint').open = $('#answer').open = false;
  $('#hint p').textContent = exercise.hint;
  $('#answer pre').textContent = '';
  $('#prev').disabled = index === 0;

  updateProgress();
  invalidate();
  if (focus) {
    $('#title').focus({preventScroll:true});
    $('section').scrollIntoView({block:'nearest'});
  }
}

function navigate(i) {
  history.pushState(null, '', '#' + exercises[i].id);
  showExercise();
}
$('.skip').onclick = event => {
  event.preventDefault();
  editor.focus();
};
$('#list').onclick = event => {
  const link = event.target.closest('a');
  if (!link || event.ctrlKey || event.metaKey || event.shiftKey) return;
  event.preventDefault();
  navigate(exercises.findIndex(e => e.id === link.id));
};
$('#choose').onchange = event => navigate(event.target.selectedIndex);
$('#prev').onclick = () => navigate(index - 1);
$('#next').onclick = () => navigate((index + 1) % exercises.length);
window.onhashchange = () => {
  if (location.hash !== '#editor') showExercise();
};
editor.oninput = () => {
  if (running) stop();
  drafts.set(exercises[index].id, editor.value);
  invalidate();
};
$('#reset').onclick = () => {
  stop();
  drafts.delete(exercises[index].id);
  editor.value = exercises[index].starter;
  invalidate();
  editor.focus();
};

function stop(message) {
  if (!running && !worker) return;
  worker?.terminate();
  worker = null;
  finish();
  if (message) say(message, 'error');
}

function finish() {
  running = false;
  clearTimeout(timer);
  const focused = document.activeElement === $('#stop');
  $('#stop').hidden = true;
  $('#run').hidden = false;
  $('#check').disabled = false;
  $('#engine').textContent = language + ' in your browser';
  if (focused) $('#run').focus({preventScroll:true});
}
$('#stop').onclick = () => stop(sqlMode ? 'Query stopped. Your next run starts fresh.' : 'Stopped. Check that your loop has a way to end, then run again.');

function loadError() {
  stop(language + ' could not load. Check your connection and press Run again.');
}

$('#run').onclick = async () => {
  if (!editor.value.trim()) {
    say('Type some ' + language + ' first. Open Hint if you need a starting point.');
    return;
  }
  invalidate();
  const cold = !worker;
  const runId = ++generation;
  running = true;
  $('#run').hidden = true;
  $('#stop').hidden = false;
  $('#check').disabled = true;
  $('#stop').focus({preventScroll:true});
  $('#engine').textContent = cold ? 'Loading ' + language + '…' : 'Starting…';
  say(cold ? 'Loading ' + language + '. The first run may take a moment.' : 'Starting…');
  // Create the worker *after* the page is controlled so its first imports are cached.
  if (cold) await Promise.race([prepared, new Promise(resolve => setTimeout(resolve, 5000))]);
  if (!running || generation !== runId) return;
  try {
    worker ??= new Worker('worker.js');
  } catch {
    return loadError();
  }
  const current = worker;
  timer = setTimeout(loadError, 60000);
  current.onerror = () => { if (worker === current) loadError(); };
  current.onmessage = ({data}) => {
    if (!running || worker !== current) return;
    if (data.type === 'failure') return loadError();
    if (data.type === 'ready') {
      offlineStatus();
      save('tried');
      $('#engine').textContent = 'Running…';
      say('Running. Press Stop to interrupt.');
      clearTimeout(timer);
      timer = setTimeout(() => stop(sqlMode ? 'Stopped after 5 seconds. Check your query.' : 'Stopped after 5 seconds. Does your loop have a way to end?'), 5000);
      return;
    }
    finish();
    result = data;
    if (sqlMode) return showSqlResult(data);
    $('#output').hidden = Boolean(data.error || (data.bars && !data.output));
    $('#output').textContent = data.output || '(no output)';
    if (data.error) {
      markError(data);
    } else {
      drawChart(data.bars);
      say('Run finished. Press Check to review.');
    }
  };
  const task = exercises[index];
  current.postMessage(sqlMode ? {code:editor.value, task, tables:shopTables(index)}
    : {code:editor.value, tests:task.tests});
};

$('#check').onclick = () => {
  if (!result) return say('Press Run first so I can check your latest code.');
  if (sqlMode) {
    if (result.error || result.issue) return say(result.error || result.issue, 'error');
    save('complete');
    return say('Correct! ' + exercises[index].title + ' complete. ' + $('#count').textContent + '.', 'good');
  }
  if (result.error) return markError(result);
  const exercise = exercises[index];
  const actual = result.output.replace(/\n+$/, '').split('\n');
  if (exercise.id === 'chart') {
    if (!exercise.rows.every((row, i) => result.bars?.[i] === row[1])) {
      return say('Pass all three counts in Monday, Tuesday, Wednesday order to chart().', 'error');
    }
    save('complete');
    return say('Correct! Chart complete. ' + $('#count').textContent + '.', 'good');
  }
  const expected = exercise.expected.split('\n');
  const mismatch = expected.findIndex((line, i) => actual[i] === undefined || !matches(actual[i], line, exercise.id));
  if (mismatch >= 0) {
    const got = actual[mismatch] ? 'got “' + actual[mismatch].slice(0, 60) + '”' : 'nothing printed';
    say('Line ' + (mismatch + 1) + ': expected “' + expected[mismatch] + '”, ' + got + '. ' + exercise.advice, 'error');
  } else if (actual.length > expected.length) {
    say('The answers match! Remove the extra output after line ' + expected.length + '.', 'error');
  } else if (result.issue) {
    say(result.issue, 'error');
  } else {
    save('complete');
    say('Correct! ' + exercise.title + ' complete. ' + $('#count').textContent + '.', 'good');
  }
};

$('#theme').onclick = () => {
  const light = document.documentElement.classList.toggle('light');
  $('#theme').textContent = light ? 'Dark mode' : 'Light mode';
};
$('#download').onclick = () => {
  const link = document.createElement('a');
  link.href = URL.createObjectURL(new Blob([JSON.stringify(progress, null, 2)], {type:'application/json'}));
  link.download = language.toLowerCase() + '-progress.json';
  link.click();
  setTimeout(() => URL.revokeObjectURL(link.href), 1000);
};
$('#clear').onclick = () => $('dialog').showModal();
$('dialog form').onsubmit = event => {
  // The close event is queued and can be lost on immediate reload.
  if (event.submitter?.value !== 'clear') return;
  event.preventDefault();
  $('dialog').close();
  progress = {};
  drafts.clear();
  try { localStorage.removeItem(key); } catch { storageWarning(); }
  stop();
  showExercise();
  say('Progress cleared. Press Run to start again.');
};
showExercise(false);
if (standalone) {
  $('#setup').hidden = false;
  $('.layout').hidden = $('#placement').hidden = true;
}
