const jwt = require('jsonwebtoken');
const env = require('../config/env');
const userModel = require('../models/userModel');

/**
 * Parses a raw HTTP Cookie header string into key-value pairs without third-party middleware.
 */
function parseCookies(cookieHeader) {
  const cookies = {};
  if (!cookieHeader) return cookies;

  for (const part of cookieHeader.split(';')) {
    const eqIdx = part.indexOf('=');
    if (eqIdx === -1) continue;
    const key = part.slice(0, eqIdx).trim();
    const rawVal = part.slice(eqIdx + 1).trim();
    if (!key) continue;
    try {
      cookies[key] = decodeURIComponent(rawVal);
    } catch {
      cookies[key] = rawVal;
    }
  }
  return cookies;
}

/**
 * Extracts a JWT from Authorization Bearer header or Cookie (`token=...`).
 */
function extractTokenFromHeaders(headers = {}) {
  const authHeader = headers.authorization || headers.Authorization;
  if (typeof authHeader === 'string' && authHeader.startsWith('Bearer ')) {
    const bearer = authHeader.slice(7).trim();
    if (bearer) return bearer;
  }

  const cookies = parseCookies(headers.cookie);
  if (cookies.token) {
    return cookies.token;
  }
  return null;
}

function verifyTokenAndLoadUser(token) {
  const decoded = jwt.verify(token, env.jwtSecret);
  const userRow = userModel.findById(decoded.sub);
  if (!userRow || !userRow.is_active) {
    return null;
  }
  return userModel.sanitizeUser(userRow);
}

/**
 * Protects REST routes using stateless JWT verification (403 when missing, 401 when invalid/expired).
 */
function requireAuth(req, res, next) {
  const token = extractTokenFromHeaders(req.headers);
  if (!token) {
    return res.status(403).json({ message: 'No token provided' });
  }

  try {
    const user = verifyTokenAndLoadUser(token);
    if (!user) {
      return res.status(401).json({ message: 'Account no longer active or not found' });
    }
    req.user = user;
    return next();
  } catch {
    return res.status(401).json({ message: 'Invalid or expired token' });
  }
}

/**
 * Enforces Role-Based Access Control (RBAC) on top of requireAuth.
 */
function requireRole(...allowedRoles) {
  return (req, res, next) => {
    if (!req.user) {
      return res.status(403).json({ message: 'No token provided' });
    }
    if (!allowedRoles.includes(req.user.role)) {
      return res.status(403).json({ message: 'Access denied: insufficient role permissions' });
    }
    return next();
  };
}

module.exports = {
  parseCookies,
  extractTokenFromHeaders,
  verifyTokenAndLoadUser,
  requireAuth,
  requireRole,
};
