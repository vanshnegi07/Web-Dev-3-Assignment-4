const { getDb } = require('../config/db');
const { generateObjectId } = require('../utils/id');

function sanitizeUser(row) {
  if (!row) return null;
  return {
    id: row.id,
    username: row.username,
    email: row.email,
    role: row.role,
    isActive: Boolean(row.is_active),
    createdAt: row.created_at,
    updatedAt: row.updated_at,
  };
}

function findById(id) {
  const row = getDb().prepare('SELECT * FROM users WHERE id = ?').get(id);
  return row || null;
}

function findByEmail(email) {
  const normalized = String(email || '').trim().toLowerCase();
  const row = getDb().prepare('SELECT * FROM users WHERE LOWER(email) = ?').get(normalized);
  return row || null;
}

function findByUsername(username) {
  const normalized = String(username || '').trim().toLowerCase();
  const row = getDb().prepare('SELECT * FROM users WHERE LOWER(username) = ?').get(normalized);
  return row || null;
}

function createUser({ username, email, passwordHash, role = 'user' }) {
  const id = generateObjectId();
  const now = new Date().toISOString();
  const cleanUsername = String(username).trim();
  const cleanEmail = String(email).trim().toLowerCase();

  getDb()
    .prepare(
      `INSERT INTO users (id, username, email, password_hash, role, is_active, created_at, updated_at)
       VALUES (?, ?, ?, ?, ?, 1, ?, ?)`
    )
    .run(id, cleanUsername, cleanEmail, passwordHash, role, now, now);

  return sanitizeUser(findById(id));
}

function listUsers() {
  const rows = getDb()
    .prepare('SELECT * FROM users ORDER BY created_at DESC')
    .all();
  return rows.map(sanitizeUser);
}

function updateUserRole(id, role) {
  const now = new Date().toISOString();
  const result = getDb()
    .prepare('UPDATE users SET role = ?, updated_at = ? WHERE id = ?')
    .run(role, now, id);
  if (result.changes === 0) return null;
  return sanitizeUser(findById(id));
}

function countUsers() {
  const row = getDb().prepare('SELECT COUNT(*) AS count FROM users').get();
  return row.count;
}

module.exports = {
  sanitizeUser,
  findById,
  findByEmail,
  findByUsername,
  createUser,
  listUsers,
  updateUserRole,
  countUsers,
};
