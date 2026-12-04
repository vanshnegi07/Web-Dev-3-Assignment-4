const { getDb } = require('../config/db');

function recordEvent({ eventName, actorId = null, actorUsername = null, entityType = null, entityId = null, details = null }) {
  const now = new Date().toISOString();
  const detailsJson = details ? JSON.stringify(details) : null;

  const result = getDb()
    .prepare(
      `INSERT INTO event_logs (event_name, actor_id, actor_username, entity_type, entity_id, details_json, created_at)
       VALUES (?, ?, ?, ?, ?, ?, ?)`
    )
    .run(eventName, actorId, actorUsername, entityType, entityId, detailsJson, now);

  return {
    id: Number(result.lastInsertRowid),
    eventName,
    actorId,
    actorUsername,
    entityType,
    entityId,
    details,
    createdAt: now,
  };
}

function listRecentEvents(limit = 50) {
  const rows = getDb()
    .prepare('SELECT * FROM event_logs ORDER BY id DESC LIMIT ?')
    .all(limit);
  return rows.map((row) => ({
    id: row.id,
    eventName: row.event_name,
    actorId: row.actor_id,
    actorUsername: row.actor_username,
    entityType: row.entity_type,
    entityId: row.entity_id,
    details: row.details_json ? JSON.parse(row.details_json) : null,
    createdAt: row.created_at,
  }));
}

module.exports = {
  recordEvent,
  listRecentEvents,
};
