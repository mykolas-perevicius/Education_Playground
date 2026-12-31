const sqlMode = new URLSearchParams(location.search).get('path') === 'sql';
const exercises = sqlMode ? sqlExercises : pythonExercises;
const language = sqlMode ? 'SQL' : 'Python';

function setupSql() {
  $('#switch').textContent = 'Python practice →';
  $('#switch').href = 'index.html';
  $('h1').textContent = 'SQL from zero';
  $('.intro p').textContent = 'Query a fictional bike repair shop using SQLite.';
  $('#placement').hidden = true;
  $('#shop').hidden = false;
  $('#lesson').hidden = true;
  $('#editor').wrap = 'soft';
  $('#editor').setAttribute('aria-describedby', 'teaching goal');
  $('#editorLabel').textContent = 'SQL · SQLite';
  $('#reset').textContent = 'Reset query';
  $('.console h3').textContent = 'Results';
  $('progress').max = exercises.length;
  $('dialog p').textContent = 'Remove attempts, completions and edits for these 20 SQL exercises? Python progress stays saved.';
  $('#offline').textContent = 'First Run downloads up to 15 MB for offline SQL practice.';
  document.body.classList.add('sql');
}

function shopTables(i) {
  const names = i < 5 ? ['customers'] : i < 10 ? ['customers', 'bikes', 'visits'] : Object.keys(shop);
  return Object.fromEntries(names.map(name => [name, shop[name]]));
}

function addGrid(parent, caption, data) {
  const area = document.createElement('div');
  area.className = 'grid-scroll';
  area.tabIndex = 0;
  area.setAttribute('role', 'region');
  area.setAttribute('aria-label', caption);
  const table = document.createElement('table');
  table.createCaption().textContent = caption;
  const header = table.createTHead().insertRow();
  for (const name of data.columns) {
    const cell = document.createElement('th');
    cell.scope = 'col';
    cell.textContent = name || '(unnamed)';
    header.append(cell);
  }
  const body = table.createTBody();
  for (const row of data.rows) {
    const tr = body.insertRow();
    for (const value of row) {
      const cell = tr.insertCell();
      cell.textContent = value === null ? 'NULL' : value === '' ? "''" : String(value);
      if (value === null || value === '') cell.className = 'special';
    }
  }
  area.append(table);
  parent.append(area);
}

function showShop(i, task) {
  $('#teaching').textContent = task.teach;
  const tables = shopTables(i);
  $('#schema').replaceChildren();
  for (const [name, data] of Object.entries(tables)) {
    const details = document.createElement('details');
    const summary = document.createElement('summary');
    summary.textContent = name + ' · ' + data.columns.join(', ');
    details.append(summary);
    addGrid(details, name + ' · ' + data.rows.length + ' rows', data);
    details.open = i === 0;
    $('#schema').append(details);
  }
  $('#sqlRule').textContent = task.write || task.index
    ? 'Run wraps your statement in BEGIN and ROLLBACK. Check compares the preview.'
    : 'Run one statement. ' + (task.ordered ? 'Row order matters here.' : 'Any row order is fine.') + ' Column labels may vary.';
}

function showSqlResult(data) {
  if (data.error) {
    say(data.error, 'error');
    return;
  }
  const output = $('#results');
  const count = data.grid.rows.length;
  const heading = data.indexName !== undefined ? 'Index ' + data.indexName :
    data.rolledBack ? 'Preview before rollback' : 'Query result';
  addGrid(output, heading + ' · ' + count + (count === 1 ? ' row' : ' rows'), data.grid);
  if (data.before) addGrid(output, 'Plan before your index', data.before);
  if (data.plan) addGrid(output, data.before ? 'Plan after your index' : 'Query plan', data.plan);
  say(count + (count === 1 ? ' row.' : ' rows.') +
    (data.rolledBack ? ' Rolled back. The shop is unchanged.' : '') + ' Press Check to review.');
}
