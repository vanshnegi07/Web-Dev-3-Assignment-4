const { Server } = require('socket.io');
const { extractTokenFromHeaders, verifyTokenAndLoadUser } = require('../middleware/authMiddleware');
const chatModel = require('../models/chatModel');
const appEvents = require('../events/appEvents');

const DEFAULT_ROOM = 'general';

function sanitizeRoomName(rawRoom) {
  const cleaned = String(rawRoom || DEFAULT_ROOM).trim().toLowerCase();
  return cleaned.replace(/[^a-z0-9_-]/g, '').slice(0, 32) || DEFAULT_ROOM;
}

/**
 * Attaches Socket.IO to the HTTP server with JWT handshake verification,
 * room management, persistent message history, and EventEmitter integration.
 */
function initChatSocket(httpServer, { clientOrigin } = {}) {
  const io = new Server(httpServer, {
    cors: {
      origin: clientOrigin || true,
      credentials: true,
    },
  });

  appEvents.attachSocketServer(io);

  io.use((socket, next) => {
    const authToken = socket.handshake.auth && socket.handshake.auth.token;
    const token = authToken || extractTokenFromHeaders(socket.handshake.headers);

    if (!token) {
      return next(new Error('No token provided'));
    }

    try {
      const user = verifyTokenAndLoadUser(token);
      if (!user) {
        return next(new Error('Account inactive or not found'));
      }
      socket.user = user;
      return next();
    } catch {
      return next(new Error('Invalid or expired token'));
    }
  });

  io.on('connection', (socket) => {
    const user = socket.user;
    socket.currentRoom = DEFAULT_ROOM;

    // Personal & role rooms allow EventEmitter listeners to push targeted updates.
    socket.join(`user:${user.id}`);
    socket.join(`role:${user.role}`);
    socket.join(DEFAULT_ROOM);

    if (process.env.NODE_ENV !== 'test') {
      console.log(`User connected: ${socket.id} (${user.username})`);
      console.log(`${socket.id} joined room ${DEFAULT_ROOM}`);
    }

    socket.emit('roomHistory', {
      room: DEFAULT_ROOM,
      messages: chatModel.getRoomHistory(DEFAULT_ROOM, 50),
    });

    appEvents.emit('chat:joined', {
      actorId: user.id,
      actorUsername: user.username,
      entityType: 'room',
      entityId: DEFAULT_ROOM,
      details: { socketId: socket.id },
    });

    socket.to(DEFAULT_ROOM).emit('systemNotice', {
      room: DEFAULT_ROOM,
      text: `${user.username} joined #${DEFAULT_ROOM}`,
      createdAt: new Date().toISOString(),
    });

    socket.on('joinRoom', (rawRoom) => {
      const targetRoom = sanitizeRoomName(rawRoom);
      const prevRoom = socket.currentRoom;

      if (prevRoom && prevRoom !== targetRoom) {
        socket.leave(prevRoom);
      }
      socket.join(targetRoom);
      socket.currentRoom = targetRoom;

      if (process.env.NODE_ENV !== 'test') {
        console.log(`${socket.id} joined room ${targetRoom}`);
      }

      socket.emit('roomHistory', {
        room: targetRoom,
        messages: chatModel.getRoomHistory(targetRoom, 50),
      });

      appEvents.emit('chat:joined', {
        actorId: user.id,
        actorUsername: user.username,
        entityType: 'room',
        entityId: targetRoom,
        details: { socketId: socket.id },
      });

      socket.to(targetRoom).emit('systemNotice', {
        room: targetRoom,
        text: `${user.username} joined #${targetRoom}`,
        createdAt: new Date().toISOString(),
      });
    });

    socket.on('chatMessage', (payload = {}) => {
      const room = sanitizeRoomName(payload.room || socket.currentRoom);
      const text = String(payload.message || '').trim();
      if (!text) return;

      const saved = chatModel.createMessage({
        room,
        senderId: user.id,
        senderUsername: user.username,
        senderRole: user.role,
        message: text.slice(0, 1000),
      });

      if (process.env.NODE_ENV !== 'test') {
        console.log(`[${room}] ${user.username}: ${saved.message}`);
      }

      io.to(room).emit('chatMessage', saved);

      appEvents.emit('chat:message', {
        actorId: user.id,
        actorUsername: user.username,
        entityType: 'chat_message',
        entityId: saved._id,
        details: { room, preview: saved.message.slice(0, 60) },
      });
    });

    socket.on('typing', (payload = {}) => {
      const room = sanitizeRoomName(payload.room || socket.currentRoom);
      socket.to(room).emit('typing', {
        room,
        username: user.username,
        isTyping: Boolean(payload.isTyping),
      });
    });

    socket.on('disconnect', () => {
      if (process.env.NODE_ENV !== 'test') {
        console.log(`User disconnected: ${socket.id} (${user.username})`);
      }
    });
  });

  return io;
}

module.exports = { initChatSocket };
