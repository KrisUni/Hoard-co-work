const $ = id => document.getElementById(id);
const canvas = $('canvas'), world = $('world');
const selected = new Set();
let board, editing, zoom = 1, left = 0, topOffset = 0, gesture;

function element(tag, text) {
  const item = document.createElement(tag);
  item.textContent = text;
  return item;
}

function status(message) {
  $('status').textContent = message;
}

function hint() {
  status($('agent').value === 'Demo' ? 'Demo runs locally · Shift-click to select more notes'
    : 'Codex uses your CLI account and permissions · Usage may be billed');
}

function transform() {
  world.style.transform = 'translate(' + left + 'px,' + topOffset + 'px) scale(' + zoom + ')';
  canvas.style.backgroundPosition = left + 'px ' + topOffset + 'px';
  canvas.style.backgroundSize = 22 * zoom + 'px ' + 22 * zoom + 'px';
  $('reset').textContent = Math.round(100 * zoom) + '%';
}

function setZoom(value, x = canvas.clientWidth / 2, y = canvas.clientHeight / 2) {
  const next = Math.min(2, Math.max(.25, value));
  left = x - (x - left) * next / zoom;
  topOffset = y - (y - topOffset) * next / zoom;
  zoom = next;
  transform();
}

function selection() {
  for (const tile of world.children) tile.classList.toggle('selected', selected.has(tile.id));
  $('selection').textContent = selected.size ? selected.size + ' selected' : 'No cards selected';
}

function choose(id, multi) {
  if (!multi) selected.clear();
  if (selected.has(id)) selected.delete(id);
  else selected.add(id);
  selection();
}

function render() {
  world.replaceChildren();
  $('empty').hidden = board.cards.length > 0;
  for (const card of board.cards) {
    const tile = element('article', '');
    tile.id = card.id;
    tile.style.left = card.x + 'px';
    tile.style.top = card.y + 'px';
    const bar = element('div', card.author + '  ·  v' + card.revision);
    bar.className = 'cardbar';
    const edit = element('button', 'Edit');
    edit.onclick = event => { event.stopPropagation(); openEditor(card); };
    bar.append(edit);
    tile.append(bar, element('pre', card.text));
    tile.tabIndex = 0;
    tile.onkeydown = e => {
      if (e.target === tile && e.key === 'Enter') choose(card.id, e.shiftKey);
    };
    tile.onclick = e => choose(card.id, e.shiftKey || e.metaKey || e.ctrlKey);
    world.append(tile);
  }
  selection();
}

async function refresh(focus) {
  const response = await fetch('/board');
  if (!response.ok) throw Error('Cannot load board.');
  board = await response.json();
  if (!$('agent').options.length) {
    for (const name of board.providers) $('agent').add(new Option(name, name));
    hint();
  }
  if (focus) {
    selected.clear();
    selected.add(focus);
  }
  for (const id of selected) if (!board.cards.some(c => c.id === id)) selected.delete(id);
  render();
}

async function change(data, focus = false) {
  const response = await fetch('/board', {
    method: 'POST',
    headers: {'Content-Type': 'application/json', 'X-Workspace': board.token},
    body: JSON.stringify(data),
  });
  if (response.status === 403) throw Error('Server restarted. Reload the page.');
  const result = await response.json();
  if (!response.ok) throw Error(result.error);
  await refresh(focus && result.id);
  hint();
}

function ref(card) {
  return {id: card.id, revision: card.revision};
}

function position() {
  const columns = Math.max(1, Math.floor(canvas.clientWidth / zoom / 314));
  const x = Math.max(20, (canvas.clientWidth / zoom - columns * 314) / 2 + 11) - left / zoom;
  const y = 52 - topOffset / zoom;
  for (let i = 0; ; i++) {
    const spot = {x: x + i % columns * 314, y: y + Math.floor(i / columns) * 270};
    if (!board.cards.some(c => Math.abs(c.x - spot.x) < 300 && Math.abs(c.y - spot.y) < 260)) return spot;
  }
}

function openEditor(card = null) {
  editing = card;
  $('body').value = card?.text ?? '';
  $('label').textContent = card ? 'Edit card' : 'New note';
  $('remove').hidden = !card;
  $('editor').showModal();
  $('body').focus();
}

$('add').onclick = $('first').onclick = () => openEditor();
$('close').onclick = () => $('editor').close();
$('remove').onclick = async () => {
  if (!confirm('Remove this card? Run history keeps submitted inputs.')) return;
  try {
    await change({action: 'remove', ...ref(editing)});
    $('editor').close();
  } catch (e) { $('label').textContent = e.message; }
};
$('edit').onsubmit = async e => {
  e.preventDefault();
  const data = editing ? {action: 'edit', ...ref(editing)} : {action: 'add', ...position()};
  try {
    await change({...data, text: $('body').value}, true);
    $('editor').close();
  } catch (err) { $('label').textContent = err.message; }
};

$('agent').onchange = hint;
$('ask').onsubmit = async e => {
  e.preventDefault();
  if ($('send').disabled) return;
  const inputs = [...selected].map(id => ref(board.cards.find(c => c.id === id)));
  const prompt = $('prompt').value;
  $('send').disabled = true;
  status('Waiting for ' + $('agent').value + '…');
  try {
    await change({action: 'send', request: crypto.randomUUID(), agent: $('agent').value,
      prompt, inputs, ...position()}, true);
    if ($('prompt').value === prompt) $('prompt').value = '';
  } catch (err) { status(err.message); }
  finally { $('send').disabled = false; }
};
$('prompt').onkeydown = e => {
  if ((e.ctrlKey || e.metaKey) && e.key === 'Enter') $('ask').requestSubmit();
};

$('history').onclick = async () => {
  try { await refresh(); } catch (e) { status(e.message); return; }
  $('entries').replaceChildren();
  if (!board.runs.length) $('entries').append(element('p', 'Your first request will appear here.'));
  for (const run of [...board.runs].reverse()) {
    const details = element('details', '');
    details.append(element('summary', run.agent + ' · ' + run.status + ' · ' + run.prompt.slice(0, 60)));
    details.append(element('pre', run.prompt));
    for (const c of run.inputs) details.append(element('pre', c.author + ' · v' + c.revision + '\n' + c.text));
    $('entries').append(details);
  }
  $('log').showModal();
};
$('dismiss').onclick = () => $('log').close();

canvas.onpointerdown = e => {
  if (e.button !== 0 || e.target.closest('button,pre,#empty')) return;
  const tile = e.target.closest('article');
  const card = board.cards.find(c => c.id === tile?.id);
  gesture = {tile, card, x: e.clientX, y: e.clientY, ox: card?.x ?? left, oy: card?.y ?? topOffset};
  (tile || canvas).setPointerCapture(e.pointerId);
};
canvas.onpointermove = e => {
  if (!gesture) return;
  const g = gesture;
  const dx = e.clientX - g.x, dy = e.clientY - g.y;
  if (Math.hypot(dx, dy) < 3 && !g.moved) return;
  g.moved = true;
  if (g.card) {
    g.tile.style.left = g.ox + dx / zoom + 'px';
    g.tile.style.top = g.oy + dy / zoom + 'px';
  } else {
    left = g.ox + dx;
    topOffset = g.oy + dy;
    transform();
  }
};
canvas.onpointerup = async () => {
  const g = gesture;
  gesture = null;
  if (!g) return;
  if (!g.moved && !g.card) { selected.clear(); selection(); }
  if (g.moved && g.card) {
    try {
      await change({action: 'move', ...ref(g.card), x: parseFloat(g.tile.style.left), y: parseFloat(g.tile.style.top)});
    } catch (e) { render(); status(e.message); }
  }
};
canvas.onpointercancel = () => { gesture = null; render(); };
canvas.addEventListener('wheel', e => {
  if (e.target.closest('pre') && !e.ctrlKey && e.target.scrollHeight > e.target.clientHeight) return;
  e.preventDefault();
  setZoom(zoom * Math.exp(-e.deltaY * .002), e.clientX, e.clientY - canvas.offsetTop);
}, {passive: false});
$('less').onclick = () => setZoom(zoom / 1.2);
$('more').onclick = () => setZoom(zoom * 1.2);
$('reset').onclick = () => { zoom = 1; left = topOffset = 0; transform(); };
refresh().catch(e => status(e.message));
