const { getDb } = require('../config/db');
const { generateObjectId } = require('../utils/id');

function formatMessage(row) {
  return {
    _id: row.id,
    room: row.room,
    senderId: row.sender_id,
    username: row.sender_username,
    role: row.sender_role,
    message: row.message,
    createdAt: row.created_at,
  };
}

function createMessage({ room, senderId, senderUsername, senderRole, message }) {
  const id = generateObjectId();
  const now = new Date().toISOString();

  getDb()
    .prepare(
      `INSERT INTO chat_messages (id, room, sender_id, sender_username, sender_role, message, created_at)
       VALUES (?, ?, ?, ?, ?, ?, ?)`
    )
    .run(id, room, senderId, senderUsername, senderRole, String(message).trim(), now);

  const row = getDb().prepare('SELECT * FROM chat_messages WHERE id = ?').get(id);
  return formatMessage(row);
}

function getRoomHistory(room, limit = 50) {
  const rows = getDb()
    .prepare(
      `SELECT * FROM (
         SELECT * FROM chat_messages WHERE room = ? ORDER BY created_at DESC LIMIT ?
       ) ORDER BY created_at ASC`
    )
    .all(room, limit);
  return rows.map(formatMessage);
}

function countMessages() {
  const row = getDb().prepare('SELECT COUNT(*) AS count FROM chat_messages').get();
  return row.count;
}

module.exports = {
  createMessage,
  getRoomHistory,
  countMessages,
};
