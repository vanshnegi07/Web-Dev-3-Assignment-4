const { EventEmitter } = require('node:events');
const eventLogModel = require('../models/eventLogModel');

class AppEventBus extends EventEmitter {
  constructor() {
    super();
    this.io = null;
    this.initialized = false;
  }

  attachSocketServer(io) {
    this.io = io;
  }

  initListeners() {
    if (this.initialized) return;
    this.initialized = true;

    const persistAndNotify = (eventName, payload, { notifyUser = false, broadcastAdmin = true } = {}) => {
      const saved = eventLogModel.recordEvent({
        eventName,
        actorId: payload.actorId || null,
        actorUsername: payload.actorUsername || null,
        entityType: payload.entityType || null,
        entityId: payload.entityId || null,
        details: payload.details || null,
      });

      if (process.env.NODE_ENV !== 'test') {
        console.log(`[event] ${eventName} actor=${payload.actorUsername || 'system'} entity=${payload.entityId || '-'}`);
      }

      if (this.io) {
        if (notifyUser && payload.actorId) {
          this.io.to(`user:${payload.actorId}`).emit('activityEvent', saved);
        }
        if (broadcastAdmin) {
          this.io.to('role:admin').emit('adminEvent', saved);
        }
      }
    };

    this.on('user:registered', (payload) => persistAndNotify('user:registered', payload));
    this.on('user:login', (payload) => persistAndNotify('user:login', payload));
    this.on('user:logout', (payload) => persistAndNotify('user:logout', payload));
    this.on('user:roleUpdated', (payload) => persistAndNotify('user:roleUpdated', payload, { notifyUser: true }));
    this.on('note:created', (payload) => persistAndNotify('note:created', payload, { notifyUser: true }));
    this.on('note:updated', (payload) => persistAndNotify('note:updated', payload, { notifyUser: true }));
    this.on('note:deleted', (payload) => persistAndNotify('note:deleted', payload, { notifyUser: true }));
    this.on('chat:joined', (payload) => persistAndNotify('chat:joined', payload));
    this.on('chat:message', (payload) => persistAndNotify('chat:message', payload));
  }
}

const appEvents = new AppEventBus();

module.exports = appEvents;
