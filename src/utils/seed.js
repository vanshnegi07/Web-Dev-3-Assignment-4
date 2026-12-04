const bcrypt = require('bcrypt');
const { getDb } = require('../config/db');
const userModel = require('../models/userModel');
const noteModel = require('../models/noteModel');
const chatModel = require('../models/chatModel');
const eventLogModel = require('../models/eventLogModel');

const SALT_ROUNDS = 10;

async function seedIfEmpty({ reset = false } = {}) {
  const db = getDb();

  if (reset) {
    db.exec(`
      DELETE FROM event_logs;
      DELETE FROM chat_messages;
      DELETE FROM notes;
      DELETE FROM users;
    `);
  }

  if (userModel.countUsers() > 0) {
    return { seeded: false };
  }

  const adminHash = await bcrypt.hash('Admin@123', SALT_ROUNDS);
  const userHash = await bcrypt.hash('Password@123', SALT_ROUNDS);

  const admin = userModel.createUser({
    username: 'admin',
    email: 'admin@secureconnect.edu',
    passwordHash: adminHash,
    role: 'admin',
  });

  const aditi = userModel.createUser({
    username: 'aditi',
    email: 'aditi@secureconnect.edu',
    passwordHash: userHash,
    role: 'user',
  });

  const rohan = userModel.createUser({
    username: 'rohan',
    email: 'rohan@secureconnect.edu',
    passwordHash: userHash,
    role: 'user',
  });

  const note1 = noteModel.createNote({
    title: 'JWT & Cookie Auth Architecture',
    content: 'Stateless HMAC-SHA256 tokens accepted via httpOnly cookies or Authorization Bearer headers.',
    ownerId: aditi.id,
  });

  const note2 = noteModel.createNote({
    title: 'EventEmitter Audit Pipeline',
    content: 'Domain events (note:created, user:login, chat:message) persist to SQLite and stream live.',
    ownerId: aditi.id,
  });

  noteModel.createNote({
    title: 'Socket.IO Room Checklist',
    content: 'Verify JWT during handshake, join general room, and broadcast messages in real time.',
    ownerId: rohan.id,
  });

  chatModel.createMessage({
    room: 'general',
    senderId: aditi.id,
    senderUsername: aditi.username,
    senderRole: aditi.role,
    message: 'Hey team, backend is ready',
  });

  chatModel.createMessage({
    room: 'general',
    senderId: rohan.id,
    senderUsername: rohan.username,
    senderRole: rohan.role,
    message: 'Testing real-time chat and JWT auth now...',
  });

  eventLogModel.recordEvent({
    eventName: 'system:seeded',
    actorId: admin.id,
    actorUsername: admin.username,
    entityType: 'system',
    entityId: note1._id,
    details: { notesSeeded: 3, usersSeeded: 3, noteSampleId: note2._id },
  });

  return { seeded: true };
}

module.exports = { seedIfEmpty };
