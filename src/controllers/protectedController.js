const userModel = require('../models/userModel');
const noteModel = require('../models/noteModel');
const chatModel = require('../models/chatModel');
const eventLogModel = require('../models/eventLogModel');
const appEvents = require('../events/appEvents');
const HttpError = require('../utils/httpError');

const ALLOWED_ROLES = ['user', 'moderator', 'admin'];

function getProfile(req, res) {
  const noteCount = noteModel.countNotesByOwner(req.user.id);
  res.status(200).json({
    user: req.user,
    noteCount,
  });
}

function getAdminDashboard(req, res) {
  res.status(200).json({
    stats: {
      totalUsers: userModel.countUsers(),
      totalNotes: noteModel.countAllNotes(),
      totalMessages: chatModel.countMessages(),
    },
    users: userModel.listUsers(),
    recentEvents: eventLogModel.listRecentEvents(30),
  });
}

function updateUserRole(req, res, next) {
  try {
    const { role } = req.body || {};
    if (!ALLOWED_ROLES.includes(role)) {
      throw new HttpError(400, `Role must be one of: ${ALLOWED_ROLES.join(', ')}`);
    }

    const updated = userModel.updateUserRole(req.params.id, role);
    if (!updated) {
      throw new HttpError(404, 'User not found');
    }

    appEvents.emit('user:roleUpdated', {
      actorId: req.user.id,
      actorUsername: req.user.username,
      entityType: 'user',
      entityId: updated.id,
      details: { targetUsername: updated.username, newRole: role },
    });

    res.status(200).json({
      message: 'User role updated',
      user: updated,
    });
  } catch (err) {
    next(err);
  }
}

function getEventLogs(req, res) {
  const limit = Math.min(Number(req.query.limit) || 40, 100);
  res.status(200).json({
    events: eventLogModel.listRecentEvents(limit),
  });
}

module.exports = {
  getProfile,
  getAdminDashboard,
  updateUserRole,
  getEventLogs,
};
