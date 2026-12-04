const state = {
  user: null,
  token: null,
  socket: null,
  room: 'general',
  notes: [],
  activities: [],
};

const els = {
  authView: document.getElementById('authView'),
  workspaceView: document.getElementById('workspaceView'),
  tabLogin: document.getElementById('tabLogin'),
  tabSignup: document.getElementById('tabSignup'),
  loginForm: document.getElementById('loginForm'),
  signupForm: document.getElementById('signupForm'),
  authFeedback: document.getElementById('authFeedback'),
  authTitle: document.getElementById('authTitle'),
  userBadge: document.getElementById('userBadge'),
  socketBadge: document.getElementById('socketBadge'),
  logoutBtn: document.getElementById('logoutBtn'),
  noteForm: document.getElementById('noteForm'),
  editingNoteId: document.getElementById('editingNoteId'),
  noteTitle: document.getElementById('noteTitle'),
  noteContent: document.getElementById('noteContent'),
  saveNoteBtn: document.getElementById('saveNoteBtn'),
  cancelEditBtn: document.getElementById('cancelEditBtn'),
  notesList: document.getElementById('notesList'),
  notesCountBadge: document.getElementById('notesCountBadge'),
  roomSelect: document.getElementById('roomSelect'),
  chatMessages: document.getElementById('chatMessages'),
  chatForm: document.getElementById('chatForm'),
  chatInput: document.getElementById('chatInput'),
  typingStatus: document.getElementById('typingStatus'),
  checkProfileBtn: document.getElementById('checkProfileBtn'),
  checkAdminBtn: document.getElementById('checkAdminBtn'),
  rbacOutput: document.getElementById('rbacOutput'),
  activityFeed: document.getElementById('activityFeed'),
};

async function api(url, options = {}) {
  const headers = { ...(options.headers || {}) };
  if (options.body && !headers['Content-Type']) {
    headers['Content-Type'] = 'application/json';
  }
  if (state.token) {
    headers.Authorization = `Bearer ${state.token}`;
  }
  const res = await fetch(url, {
    ...options,
    headers,
    credentials: 'include',
  });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    const err = new Error(data.message || `HTTP ${res.status}`);
    err.status = res.status;
    err.data = data;
    throw err;
  }
  return data;
}

function showAuthFeedback(msg, isError = false) {
  els.authFeedback.textContent = msg;
  els.authFeedback.className = `feedback ${isError ? 'error' : 'ok'}`;
  els.authFeedback.classList.remove('hidden');
}

function switchAuthTab(mode) {
  const isLogin = mode === 'login';
  els.tabLogin.classList.toggle('active', isLogin);
  els.tabSignup.classList.toggle('active', !isLogin);
  els.loginForm.classList.toggle('hidden', !isLogin);
  els.signupForm.classList.toggle('hidden', isLogin);
  els.authTitle.textContent = isLogin ? 'Sign In to SecureConnect' : 'Register New Account';
  els.authFeedback.classList.add('hidden');
}

function pushActivity(item) {
  state.activities.unshift(item);
  state.activities = state.activities.slice(0, 15);
  els.activityFeed.innerHTML = '';
  for (const ev of state.activities) {
    const row = document.createElement('div');
    row.className = 'activity-row';
    const left = document.createElement('span');
    left.innerHTML = `<strong>${escapeHtml(ev.eventName)}</strong> · ${escapeHtml(ev.actorUsername || 'system')}`;
    const right = document.createElement('span');
    right.className = 'mono';
    right.textContent = new Date(ev.createdAt).toLocaleTimeString();
    row.append(left, right);
    els.activityFeed.appendChild(row);
  }
}

function escapeHtml(str) {
  return String(str || '')
    .replaceAll('&', '&amp;')
    .replaceAll('<', '&lt;')
    .replaceAll('>', '&gt;')
    .replaceAll('"', '&quot;');
}

function renderNotes() {
  els.notesCountBadge.textContent = `${state.notes.length} note${state.notes.length === 1 ? '' : 's'}`;
  els.notesList.innerHTML = '';

  if (state.notes.length === 0) {
    els.notesList.innerHTML = '<p class="subtitle">No notes yet. Create your first protected note above.</p>';
    return;
  }

  for (const note of state.notes) {
    const card = document.createElement('div');
    card.className = 'note-item';
    card.innerHTML = `
      <h4>${escapeHtml(note.title)}</h4>
      <p>${escapeHtml(note.content)}</p>
      <div class="note-meta">
        <span class="mono">ID: ${escapeHtml(note._id.slice(0, 10))}…</span>
        <div class="row-gap">
          <button class="btn btn-outline btn-sm" data-action="edit" data-id="${escapeHtml(note._id)}">Edit</button>
          <button class="btn btn-danger btn-sm" data-action="delete" data-id="${escapeHtml(note._id)}">Delete</button>
        </div>
      </div>
    `;
    els.notesList.appendChild(card);
  }
}

async function loadNotes() {
  state.notes = await api('/api/notes');
  renderNotes();
}

function appendChatMessage(msg) {
  const div = document.createElement('div');
  const isSelf = state.user && msg.senderId === state.user.id;
  div.className = `chat-msg ${isSelf ? 'self' : ''}`;
  div.innerHTML = `
    <div class="chat-msg-head">
      <strong>${escapeHtml(msg.username)} <span class="mono">[${escapeHtml(msg.role)}]</span></strong>
      <span class="mono">${new Date(msg.createdAt).toLocaleTimeString()}</span>
    </div>
    <div>${escapeHtml(msg.message)}</div>
  `;
  els.chatMessages.appendChild(div);
  els.chatMessages.scrollTop = els.chatMessages.scrollHeight;
}

function appendNotice(text) {
  const div = document.createElement('div');
  div.className = 'chat-notice';
  div.textContent = text;
  els.chatMessages.appendChild(div);
  els.chatMessages.scrollTop = els.chatMessages.scrollHeight;
}

function connectSocket() {
  if (state.socket) {
    state.socket.disconnect();
  }

  const socket = io({
    auth: state.token ? { token: state.token } : undefined,
    withCredentials: true,
  });
  state.socket = socket;

  socket.on('connect', () => {
    els.socketBadge.textContent = `Socket: #${state.room}`;
    els.socketBadge.className = 'badge badge-teal';
  });

  socket.on('disconnect', () => {
    els.socketBadge.textContent = 'Socket: Offline';
    els.socketBadge.className = 'badge badge-muted';
  });

  socket.on('roomHistory', ({ room, messages }) => {
    state.room = room;
    els.socketBadge.textContent = `Socket: #${room}`;
    els.chatInput.placeholder = `Send a message to #${room}...`;
    els.chatMessages.innerHTML = '';
    for (const msg of messages) {
      appendChatMessage(msg);
    }
  });

  socket.on('chatMessage', (msg) => {
    if (msg.room === state.room) {
      appendChatMessage(msg);
    }
  });

  socket.on('systemNotice', (notice) => {
    if (notice.room === state.room) {
      appendNotice(notice.text);
    }
  });

  socket.on('typing', ({ room, username, isTyping }) => {
    if (room === state.room) {
      els.typingStatus.textContent = isTyping ? `${username} is typing...` : '';
    }
  });

  socket.on('activityEvent', (ev) => pushActivity(ev));
  socket.on('adminEvent', (ev) => pushActivity(ev));
}

function enterWorkspace(user, token) {
  state.user = user;
  if (token) state.token = token;
  els.authView.classList.add('hidden');
  els.workspaceView.classList.remove('hidden');
  els.logoutBtn.classList.remove('hidden');
  els.userBadge.textContent = `${user.username} (${user.role})`;
  els.userBadge.className = user.role === 'admin' ? 'badge badge-amber' : 'badge badge-teal';
  loadNotes();
  connectSocket();
}

function exitWorkspace() {
  state.user = null;
  state.token = null;
  state.notes = [];
  if (state.socket) {
    state.socket.disconnect();
    state.socket = null;
  }
  els.workspaceView.classList.add('hidden');
  els.authView.classList.remove('hidden');
  els.logoutBtn.classList.add('hidden');
  els.userBadge.textContent = 'Guest';
  els.userBadge.className = 'badge badge-muted';
  els.socketBadge.textContent = 'Socket: Offline';
  els.socketBadge.className = 'badge badge-muted';
}

els.tabLogin.addEventListener('click', () => switchAuthTab('login'));
els.tabSignup.addEventListener('click', () => switchAuthTab('signup'));

document.querySelectorAll('.demo-btn').forEach((btn) => {
  btn.addEventListener('click', () => {
    switchAuthTab('login');
    document.getElementById('loginEmail').value = btn.dataset.email;
    document.getElementById('loginPassword').value = btn.dataset.pass;
    els.loginForm.requestSubmit();
  });
});

els.loginForm.addEventListener('submit', async (e) => {
  e.preventDefault();
  try {
    const email = document.getElementById('loginEmail').value;
    const password = document.getElementById('loginPassword').value;
    const data = await api('/api/auth/login', {
      method: 'POST',
      body: JSON.stringify({ email, password }),
    });
    enterWorkspace(data.user, data.token);
  } catch (err) {
    showAuthFeedback(err.message, true);
  }
});

els.signupForm.addEventListener('submit', async (e) => {
  e.preventDefault();
  try {
    const username = document.getElementById('signupUsername').value;
    const email = document.getElementById('signupEmail').value;
    const password = document.getElementById('signupPassword').value;
    await api('/api/auth/signup', {
      method: 'POST',
      body: JSON.stringify({ username, email, password }),
    });
    switchAuthTab('login');
    document.getElementById('loginEmail').value = email;
    document.getElementById('loginPassword').value = password;
    showAuthFeedback('Account created! You can now log in.');
  } catch (err) {
    showAuthFeedback(err.message, true);
  }
});

els.logoutBtn.addEventListener('click', async () => {
  await api('/api/auth/logout', { method: 'POST' }).catch(() => {});
  exitWorkspace();
});

els.noteForm.addEventListener('submit', async (e) => {
  e.preventDefault();
  const editId = els.editingNoteId.value;
  const payload = {
    title: els.noteTitle.value,
    content: els.noteContent.value,
  };
  if (editId) {
    await api(`/api/notes/${editId}`, { method: 'PUT', body: JSON.stringify(payload) });
  } else {
    await api('/api/notes', { method: 'POST', body: JSON.stringify(payload) });
  }
  els.editingNoteId.value = '';
  els.noteTitle.value = '';
  els.noteContent.value = '';
  els.saveNoteBtn.textContent = 'Create Note';
  els.cancelEditBtn.classList.add('hidden');
  await loadNotes();
});

els.cancelEditBtn.addEventListener('click', () => {
  els.editingNoteId.value = '';
  els.noteTitle.value = '';
  els.noteContent.value = '';
  els.saveNoteBtn.textContent = 'Create Note';
  els.cancelEditBtn.classList.add('hidden');
});

els.notesList.addEventListener('click', async (e) => {
  const btn = e.target.closest('button[data-action]');
  if (!btn) return;
  const { action, id } = btn.dataset;
  if (action === 'edit') {
    const note = state.notes.find((n) => n._id === id);
    if (!note) return;
    els.editingNoteId.value = note._id;
    els.noteTitle.value = note.title;
    els.noteContent.value = note.content;
    els.saveNoteBtn.textContent = 'Save Changes';
    els.cancelEditBtn.classList.remove('hidden');
  } else if (action === 'delete') {
    await api(`/api/notes/${id}`, { method: 'DELETE' });
    await loadNotes();
  }
});

els.roomSelect.addEventListener('change', () => {
  if (state.socket) {
    state.socket.emit('joinRoom', els.roomSelect.value);
  }
});

let typingTimer = null;
els.chatInput.addEventListener('input', () => {
  if (!state.socket) return;
  state.socket.emit('typing', { room: state.room, isTyping: true });
  clearTimeout(typingTimer);
  typingTimer = setTimeout(() => {
    state.socket?.emit('typing', { room: state.room, isTyping: false });
  }, 1000);
});

els.chatForm.addEventListener('submit', (e) => {
  e.preventDefault();
  const message = els.chatInput.value.trim();
  if (!message || !state.socket) return;
  state.socket.emit('chatMessage', { room: state.room, message });
  state.socket.emit('typing', { room: state.room, isTyping: false });
  els.chatInput.value = '';
});

async function inspectProtected(endpoint) {
  try {
    const data = await api(endpoint);
    els.rbacOutput.textContent = JSON.stringify(data, null, 2);
  } catch (err) {
    els.rbacOutput.textContent = JSON.stringify({ status: err.status, message: err.message }, null, 2);
  }
}

els.checkProfileBtn.addEventListener('click', () => inspectProtected('/api/protected/profile'));
els.checkAdminBtn.addEventListener('click', () => inspectProtected('/api/protected/admin'));

(async function bootstrap() {
  try {
    const data = await api('/api/auth/me');
    enterWorkspace(data.user, null);
  } catch {
    exitWorkspace();
  }
})();
