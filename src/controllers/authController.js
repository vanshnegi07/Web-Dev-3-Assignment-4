const bcrypt = require('bcrypt');
const jwt = require('jsonwebtoken');
const env = require('../config/env');
const userModel = require('../models/userModel');
const appEvents = require('../events/appEvents');
const HttpError = require('../utils/httpError');

const SALT_ROUNDS = 10;
const EMAIL_REGEX = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

function issueAuthCookie(res, token) {
  res.cookie('token', token, {
    httpOnly: true,
    sameSite: 'lax',
    secure: env.nodeEnv === 'production',
    maxAge: 8 * 60 * 60 * 1000,
    path: '/',
  });
}

async function signup(req, res, next) {
  try {
    const { username, email, password, role } = req.body || {};

    if (!username || String(username).trim().length < 2) {
      throw new HttpError(400, 'Username must be at least 2 characters');
    }
    if (!email || !EMAIL_REGEX.test(String(email).trim())) {
      throw new HttpError(400, 'A valid email address is required');
    }
    if (!password || String(password).length < 6) {
      throw new HttpError(400, 'Password must be at least 6 characters');
    }
    if (role && role !== 'user') {
      throw new HttpError(403, 'Public signup can only create standard user accounts');
    }

    if (userModel.findByEmail(email) || userModel.findByUsername(username)) {
      throw new HttpError(409, 'A user with this email or username already exists');
    }

    const passwordHash = await bcrypt.hash(String(password), SALT_ROUNDS);
    const created = userModel.createUser({
      username,
      email,
      passwordHash,
      role: 'user',
    });

    appEvents.emit('user:registered', {
      actorId: created.id,
      actorUsername: created.username,
      entityType: 'user',
      entityId: created.id,
      details: { email: created.email, role: created.role },
    });

    res.status(201).json({
      message: 'User registered',
      id: created.id,
      username: created.username,
      email: created.email,
    });
  } catch (err) {
    next(err);
  }
}

async function login(req, res, next) {
  try {
    const { email, username, password } = req.body || {};
    const identifier = email || username;

    if (!identifier || !password) {
      throw new HttpError(400, 'Email (or username) and password are required');
    }

    const userRow = email
      ? userModel.findByEmail(email)
      : userModel.findByUsername(username);

    if (!userRow || !userRow.is_active) {
      throw new HttpError(401, 'Invalid credentials');
    }

    const validPassword = await bcrypt.compare(String(password), userRow.password_hash);
    if (!validPassword) {
      throw new HttpError(401, 'Invalid credentials');
    }

    const safeUser = userModel.sanitizeUser(userRow);
    const token = jwt.sign(
      {
        sub: safeUser.id,
        username: safeUser.username,
        email: safeUser.email,
        role: safeUser.role,
      },
      env.jwtSecret,
      { expiresIn: env.jwtExpiresIn }
    );

    issueAuthCookie(res, token);

    appEvents.emit('user:login', {
      actorId: safeUser.id,
      actorUsername: safeUser.username,
      entityType: 'user',
      entityId: safeUser.id,
      details: { role: safeUser.role },
    });

    res.status(200).json({
      message: 'Login successful',
      token,
      user: safeUser,
    });
  } catch (err) {
    next(err);
  }
}

function logout(req, res) {
  res.clearCookie('token', { path: '/' });
  if (req.user) {
    appEvents.emit('user:logout', {
      actorId: req.user.id,
      actorUsername: req.user.username,
      entityType: 'user',
      entityId: req.user.id,
    });
  }
  res.status(200).json({ message: 'Logged out' });
}

function me(req, res) {
  res.status(200).json({ user: req.user });
}

module.exports = {
  signup,
  login,
  logout,
  me,
};
