const noteModel = require('../models/noteModel');
const appEvents = require('../events/appEvents');
const HttpError = require('../utils/httpError');

function assertNoteAccess(note, user) {
  if (!note) {
    throw new HttpError(404, 'Note not found');
  }
  if (note.owner !== user.id && user.role !== 'admin') {
    throw new HttpError(403, 'Access denied: you do not own this note');
  }
}

function createNote(req, res, next) {
  try {
    const { title, content } = req.body || {};
    if (!title || !String(title).trim()) {
      throw new HttpError(400, 'Note title is required');
    }
    if (!content || !String(content).trim()) {
      throw new HttpError(400, 'Note content is required');
    }

    const note = noteModel.createNote({
      title,
      content,
      ownerId: req.user.id,
    });

    appEvents.emit('note:created', {
      actorId: req.user.id,
      actorUsername: req.user.username,
      entityType: 'note',
      entityId: note._id,
      details: { title: note.title },
    });

    res.status(201).json(note);
  } catch (err) {
    next(err);
  }
}

function getNotes(req, res) {
  const notes = noteModel.findNotesByOwner(req.user.id);
  res.status(200).json(notes);
}

function getNoteById(req, res, next) {
  try {
    const note = noteModel.findNoteById(req.params.id);
    assertNoteAccess(note, req.user);
    res.status(200).json(note);
  } catch (err) {
    next(err);
  }
}

function updateNote(req, res, next) {
  try {
    const existing = noteModel.findNoteById(req.params.id);
    assertNoteAccess(existing, req.user);

    const { title, content } = req.body || {};
    if (title !== undefined && !String(title).trim()) {
      throw new HttpError(400, 'Note title cannot be empty');
    }
    if (content !== undefined && !String(content).trim()) {
      throw new HttpError(400, 'Note content cannot be empty');
    }
    if (title === undefined && content === undefined) {
      throw new HttpError(400, 'Provide title or content to update');
    }

    const updated = noteModel.updateNote(req.params.id, { title, content });

    appEvents.emit('note:updated', {
      actorId: req.user.id,
      actorUsername: req.user.username,
      entityType: 'note',
      entityId: updated._id,
      details: { title: updated.title },
    });

    res.status(200).json(updated);
  } catch (err) {
    next(err);
  }
}

function deleteNote(req, res, next) {
  try {
    const existing = noteModel.findNoteById(req.params.id);
    assertNoteAccess(existing, req.user);

    noteModel.deleteNote(req.params.id);

    appEvents.emit('note:deleted', {
      actorId: req.user.id,
      actorUsername: req.user.username,
      entityType: 'note',
      entityId: existing._id,
      details: { title: existing.title },
    });

    res.status(200).json({ message: 'Note deleted', _id: existing._id });
  } catch (err) {
    next(err);
  }
}

function getAllNotesAdmin(req, res) {
  const notes = noteModel.findAllNotesWithOwners();
  res.status(200).json(notes);
}

module.exports = {
  createNote,
  getNotes,
  getNoteById,
  updateNote,
  deleteNote,
  getAllNotesAdmin,
};
