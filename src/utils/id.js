const crypto = require('node:crypto');

/**
 * Generates a 24-character hexadecimal identifier compatible with Document/ObjectId style APIs.
 */
function generateObjectId() {
  return crypto.randomBytes(12).toString('hex');
}

module.exports = { generateObjectId };
