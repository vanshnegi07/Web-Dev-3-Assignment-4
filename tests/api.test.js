const { describe, it, before, after } = require('node:test');
const assert = require('node:assert/strict');
const http = require('node:http');

const { initDb, closeDb, getDb } = require('../src/config/db');
const appEvents = require('../src/events/appEvents');
const { createApp } = require('../src/app');
const { initChatSocket } = require('../src/sockets/chatSocket');
const { seedIfEmpty } = require('../src/utils/seed');

let httpServer;
let ioServer;
let baseUrl;
let wsBaseUrl;

async function request(path, { method = 'GET', token, cookie, body } = {}) {
  const headers = {};
  if (token) headers.Authorization = `Bearer ${token}`;
  if (cookie) headers.Cookie = cookie;
  if (body !== undefined) headers['Content-Type'] = 'application/json';

  const res = await fetch(`${baseUrl}${path}`, {
    method,
    headers,
    body: body !== undefined ? JSON.stringify(body) : undefined,
  });

  const ct = res.headers.get('content-type') || '';
  const data = ct.includes('application/json') ? await res.json() : await res.text();
  return { status: res.status, data, headers: res.headers };
}

/**
 * Lightweight Engine.IO v4 / Socket.IO WebSocket test client built on Node 24's global WebSocket,
 * avoiding any extra npm test dependencies outside the allowed Lab 4 stack.
 */
function connectSocketClient(token) {
  return new Promise((resolve, reject) => {
    const ws = new WebSocket(`${wsBaseUrl}/socket.io/?EIO=4&transport=websocket`);
    const listeners = new Map();
    const backlog = new Map();
    let settled = false;

    ws.addEventListener('message', (event) => {
      const frame = String(event.data);

      // Engine.IO ping -> pong
      if (frame === '2') {
        ws.send('3');
        return;
      }

      // Engine.IO open -> send Socket.IO CONNECT packet with JWT auth
      if (frame.startsWith('0')) {
        ws.send(token ? `40${JSON.stringify({ token })}` : '40');
        return;
      }

      // Socket.IO CONNECT ack
      if (frame.startsWith('40')) {
        if (!settled) {
          settled = true;
          resolve({
            emit(eventName, payload) {
              ws.send(`42${JSON.stringify([eventName, payload])}`);
            },
            once(eventName) {
              const buffered = backlog.get(eventName);
              if (buffered && buffered.length > 0) {
                return Promise.resolve(buffered.shift());
              }
              return new Promise((resEvt) => {
                const queue = listeners.get(eventName) || [];
                queue.push(resEvt);
                listeners.set(eventName, queue);
              });
            },
            close() {
              ws.close();
            },
          });
        }
        return;
      }

      // Socket.IO CONNECT_ERROR
      if (frame.startsWith('44')) {
        if (!settled) {
          settled = true;
          const errPayload = JSON.parse(frame.slice(2));
          ws.close();
          reject(new Error(errPayload.message || 'Socket connection rejected'));
        }
        return;
      }

      // Socket.IO EVENT
      if (frame.startsWith('42')) {
        const [eventName, payload] = JSON.parse(frame.slice(2));
        const queue = listeners.get(eventName);
        if (queue && queue.length > 0) {
          const cb = queue.shift();
          cb(payload);
        } else {
          const buffered = backlog.get(eventName) || [];
          buffered.push(payload);
          backlog.set(eventName, buffered);
        }
      }
    });

    ws.addEventListener('error', (err) => {
      if (!settled) {
        settled = true;
        reject(err);
      }
    });
  });
}

describe('Web Dev III Lab 4 — SecureConnect Integration Suite', () => {
  let adminToken;
  let victorToken;
  let victorCookie;
  let aditiToken;
  let victorId;

  before(async () => {
    process.env.NODE_ENV = 'test';
    initDb(':memory:');
    appEvents.initListeners();
    await seedIfEmpty();

    const app = createApp();
    httpServer = http.createServer(app);
    ioServer = initChatSocket(httpServer, { clientOrigin: true });

    await new Promise((resolve) => {
      httpServer.listen(0, '127.0.0.1', () => {
        const addr = httpServer.address();
        baseUrl = `http://127.0.0.1:${addr.port}`;
        wsBaseUrl = `ws://127.0.0.1:${addr.port}`;
        resolve();
      });
    });
  });

  after(async () => {
    if (ioServer) {
      await new Promise((resolve) => ioServer.close(resolve));
    } else if (httpServer) {
      await new Promise((resolve) => httpServer.close(resolve));
    }
    closeDb();
  });

  it('serves health check and static web client', async () => {
    const health = await request('/api/health');
    assert.equal(health.status, 200);
    assert.equal(health.data.ok, true);

    const html = await request('/');
    assert.equal(html.status, 200);
    assert.match(html.data, /SecureConnect/);
  });

  it('registers users with bcrypt hashing, blocks duplicate emails, and prevents admin self-signup', async () => {
    const adminAttempt = await request('/api/auth/signup', {
      method: 'POST',
      body: {
        username: 'rogueadmin',
        email: 'rogue@example.com',
        password: 'password123',
        role: 'admin',
      },
    });
    assert.equal(adminAttempt.status, 403);

    const signup = await request('/api/auth/signup', {
      method: 'POST',
      body: {
        username: 'victor',
        email: 'victor@example.com',
        password: '123456',
      },
    });
    assert.equal(signup.status, 201);
    assert.equal(signup.data.message, 'User registered');
    assert.equal(signup.data.username, 'victor');
    assert.equal(signup.data.email, 'victor@example.com');
    assert.match(signup.data.id, /^[0-9a-f]{24}$/);
    victorId = signup.data.id;

    // Verify bcrypt hash stored in SQLite (never plaintext)
    const row = getDb().prepare('SELECT password_hash FROM users WHERE id = ?').get(victorId);
    assert.notEqual(row.password_hash, '123456');
    assert.match(row.password_hash, /^\$2[aby]\$10\$/);

    // Duplicate registration returns 409
    const dup = await request('/api/auth/signup', {
      method: 'POST',
      body: {
        username: 'victor',
        email: 'victor@example.com',
        password: '123456',
      },
    });
    assert.equal(dup.status, 409);
  });

  it('issues JWT in both JSON and httpOnly cookie on login and rejects bad credentials', async () => {
    const badLogin = await request('/api/auth/login', {
      method: 'POST',
      body: { email: 'victor@example.com', password: 'wrongpassword' },
    });
    assert.equal(badLogin.status, 401);

    const login = await request('/api/auth/login', {
      method: 'POST',
      body: { email: 'victor@example.com', password: '123456' },
    });
    assert.equal(login.status, 200);
    assert.ok(login.data.token);
    assert.equal(login.data.user.role, 'user');
    victorToken = login.data.token;

    const setCookie = login.headers.get('set-cookie') || '';
    assert.match(setCookie, /token=/);
    assert.match(setCookie, /HttpOnly/i);
    victorCookie = setCookie.split(';')[0];

    const aditiLogin = await request('/api/auth/login', {
      method: 'POST',
      body: { email: 'aditi@secureconnect.edu', password: 'Password@123' },
    });
    assert.equal(aditiLogin.status, 200);
    aditiToken = aditiLogin.data.token;

    const adminLogin = await request('/api/auth/login', {
      method: 'POST',
      body: { email: 'admin@secureconnect.edu', password: 'Admin@123' },
    });
    assert.equal(adminLogin.status, 200);
    adminToken = adminLogin.data.token;
  });

  it('blocks unauthenticated requests with 403 and enforces RBAC on protected routes', async () => {
    const noToken = await request('/api/notes');
    assert.equal(noToken.status, 403);
    assert.equal(noToken.data.message, 'No token provided');

    const badToken = await request('/api/notes', { token: 'invalid.jwt.token' });
    assert.equal(badToken.status, 401);

    // Cookie auth works on protected routes
    const profileViaCookie = await request('/api/protected/profile', { cookie: victorCookie });
    assert.equal(profileViaCookie.status, 200);
    assert.equal(profileViaCookie.data.user.username, 'victor');

    // Standard user blocked from admin route (403)
    const userOnAdmin = await request('/api/protected/admin', { token: victorToken });
    assert.equal(userOnAdmin.status, 403);

    // Admin allowed on admin route (200)
    const adminDashboard = await request('/api/protected/admin', { token: adminToken });
    assert.equal(adminDashboard.status, 200);
    assert.ok(adminDashboard.data.stats.totalUsers >= 4);

    // Admin promotes and demotes a user via RBAC endpoint
    const promote = await request(`/api/protected/admin/users/${victorId}/role`, {
      method: 'PATCH',
      token: adminToken,
      body: { role: 'moderator' },
    });
    assert.equal(promote.status, 200);
    assert.equal(promote.data.user.role, 'moderator');

    // Moderator can inspect event logs
    const modEvents = await request('/api/protected/events', { token: victorToken });
    assert.equal(modEvents.status, 200);
    assert.ok(Array.isArray(modEvents.data.events));

    // Demote back to user
    await request(`/api/protected/admin/users/${victorId}/role`, {
      method: 'PATCH',
      token: adminToken,
      body: { role: 'user' },
    });
  });

  it('supports full Notes API CRUD with strict per-user ownership isolation', async () => {
    const created = await request('/api/notes', {
      method: 'POST',
      cookie: victorCookie,
      body: {
        title: 'My First Note',
        content: 'This is my first note of web dev -III',
      },
    });
    assert.equal(created.status, 201);
    assert.equal(created.data.title, 'My First Note');
    assert.equal(created.data.owner, victorId);
    assert.ok(created.data._id);
    assert.ok(created.data.createdAt);
    assert.ok(created.data.updatedAt);

    const noteId = created.data._id;

    // Owner lists own notes
    const list = await request('/api/notes', { token: victorToken });
    assert.equal(list.status, 200);
    assert.equal(list.data.length, 1);
    assert.equal(list.data[0]._id, noteId);

    // Another user cannot read, edit, or delete Victor's note
    const otherRead = await request(`/api/notes/${noteId}`, { token: aditiToken });
    assert.equal(otherRead.status, 403);

    const otherDelete = await request(`/api/notes/${noteId}`, {
      method: 'DELETE',
      token: aditiToken,
    });
    assert.equal(otherDelete.status, 403);

    // Owner updates note
    const updated = await request(`/api/notes/${noteId}`, {
      method: 'PUT',
      token: victorToken,
      body: { title: 'My Updated Note', content: 'Updated securely via JWT' },
    });
    assert.equal(updated.status, 200);
    assert.equal(updated.data.title, 'My Updated Note');

    // Admin can audit all notes
    const adminAll = await request('/api/notes/admin/all', { token: adminToken });
    assert.equal(adminAll.status, 200);
    assert.ok(adminAll.data.some((n) => n._id === noteId));

    // Owner deletes note
    const deleted = await request(`/api/notes/${noteId}`, {
      method: 'DELETE',
      token: victorToken,
    });
    assert.equal(deleted.status, 200);

    const afterDelete = await request(`/api/notes/${noteId}`, { token: victorToken });
    assert.equal(afterDelete.status, 404);
  });

  it('authenticates Socket.IO with JWT, broadcasts real-time room messages, and logs EventEmitter events', async () => {
    // Reject unauthenticated Socket.IO connection
    await assert.rejects(connectSocketClient(null), /No token provided/);

    const clientA = await connectSocketClient(aditiToken);
    const clientB = await connectSocketClient(victorToken);

    try {
      // Wait for initial roomHistory on general
      const histA = await clientA.once('roomHistory');
      assert.equal(histA.room, 'general');

      // Join a dedicated room and verify real-time broadcast
      clientA.emit('joinRoom', 'lab4-room');
      clientB.emit('joinRoom', 'lab4-room');
      await clientA.once('roomHistory');
      await clientB.once('roomHistory');

      const receivePromise = clientB.once('chatMessage');
      clientA.emit('chatMessage', {
        room: 'lab4-room',
        message: 'Messages arriving in real time',
      });

      const delivered = await receivePromise;
      assert.equal(delivered.room, 'lab4-room');
      assert.equal(delivered.username, 'aditi');
      assert.equal(delivered.message, 'Messages arriving in real time');

      // Verify EventEmitter persisted lifecycle & chat events
      const eventsRes = await request('/api/protected/events', { token: adminToken });
      assert.equal(eventsRes.status, 200);
      const names = new Set(eventsRes.data.events.map((e) => e.eventName));
      for (const expected of [
        'user:registered',
        'user:login',
        'note:created',
        'note:updated',
        'note:deleted',
        'chat:joined',
        'chat:message',
      ]) {
        assert.ok(names.has(expected), `Expected EventEmitter log for ${expected}`);
      }
    } finally {
      clientA.close();
      clientB.close();
    }
  });
});
