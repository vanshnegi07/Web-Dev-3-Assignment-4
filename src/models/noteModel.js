const { getDb } = require('../config/db');
const { generateObjectId } = require('../utils/id');

function formatNote(row) {
  if (!row) return null;
  return {
    _id: row.id,
    title: row.title,
    content: row.content,
    owner: row.owner_id,
    createdAt: row.created_at,
    updatedAt: row.updated_at,
  };
}

function createNote({ title, content, ownerId }) {
  const id = generateObjectId();
  const now = new Date().toISOString();

  getDb()
    .prepare(
      `INSERT INTO notes (id, title, content, owner_id, created_at, updated_at)
       VALUES (?, ?, ?, ?, ?, ?)`
    )
    .run(id, String(title).trim(), String(content).trim(), ownerId, now, now);

  return findNoteById(id);
}

function findNotesByOwner(ownerId) {
  const rows = getDb()
    .prepare('SELECT * FROM notes WHERE owner_id = ? ORDER BY created_at ASC')
    .all(ownerId);
  return rows.map(formatNote);
}

function findAllNotesWithOwners() {
  const rows = getDb()
    .prepare(
      `SELECT n.*, u.username AS owner_username, u.email AS owner_email
       FROM notes n
       JOIN users u ON u.id = n.owner_id
       ORDER BY n.created_at DESC`
    )
    .all();
  return rows.map((row) => ({
    ...formatNote(row),
    ownerUsername: row.owner_username,
    ownerEmail: row.owner_email,
  }));
}

function findNoteById(id) {
  const row = getDb().prepare('SELECT * FROM notes WHERE id = ?').get(id);
  return formatNote(row);
}

function updateNote(id, { title, content }) {
  const existing = getDb().prepare('SELECT * FROM notes WHERE id = ?').get(id);
  if (!existing) return null;

  const nextTitle = title !== undefined ? String(title).trim() : existing.title;
  const nextContent = content !== undefined ? String(content).trim() : existing.content;
  const now = new Date().toISOString();

  getDb()
    .prepare('UPDATE notes SET title = ?, content = ?, updated_at = ? WHERE id = ?')
    .run(nextTitle, nextContent, now, id);

  return findNoteById(id);
}

function deleteNote(id) {
  const result = getDb().prepare('DELETE FROM notes WHERE id = ?').run(id);
  return result.changes > 0;
}

function countNotesByOwner(ownerId) {
  const row = getDb()
    .prepare('SELECT COUNT(*) AS count FROM notes WHERE owner_id = ?')
    .get(ownerId);
  return row.count;
}

function countAllNotes() {
  const row = getDb().prepare('SELECT COUNT(*) AS count FROM notes').get();
  return row.count;
}

module.exports = {
  createNote,
  findNotesByOwner,
  findAllNotesWithOwners,
  findNoteById,
  updateNote,
  deleteNote,
  countNotesByOwner,
  countAllNotes,
};
