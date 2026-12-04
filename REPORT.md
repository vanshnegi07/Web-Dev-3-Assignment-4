# K.R. Mangalam University, Gurugram, Haryana
## Lab 4 Assignment Report — Web Dev III (Full-Stack Web Development)

| Field | Details |
| :--- | :--- |
| **Course** | Web Dev III — Full-Stack Web Development (Unit – 4) |
| **Programme** | B.Tech CSE & Specializations |
| **Faculty Name** | Prof. Pratik Raj Verma |
| **Student Name** | Vansh Negi |
| **Roll Number** | 2501730158 |
| **Assignment** | Lab 4 — Secure Connect & Communication Platform (**SecureConnect**) |
| **Maximum Marks** | 2.5 Marks |
| **Allowed Tech Stack** | Node.js v24, Express.js, JWT (`jsonwebtoken`), `bcrypt`, `dotenv`, `Socket.IO`, SQLite (`node:sqlite`), Node.js `EventEmitter` |

---

## 1. Executive Summary & Lab Objectives

The **Secure Connect and Communication Platform (Lab 4)** requires building a secure, event-driven Node.js backend from scratch without any pre-built authentication boilerplate or chat frameworks, restricted strictly to Node.js, Express, `jsonwebtoken`, `bcrypt`, `dotenv`, `Socket.IO`, and a persistence layer.

**SecureConnect** satisfies every learning objective and restriction in the Lab 4 specification:

1. **User Authentication (`bcrypt` + JWT)**: Clean signup and login flows that hash passwords with `bcrypt` (10 salt rounds), issue stateless HMAC-SHA256 JWTs (`jsonwebtoken`), and authenticate both `httpOnly` `Cookie: token=...` headers and `Authorization: Bearer <token>` headers.
2. **Protected Routes & RBAC**: Centralized `requireAuth` (`403 No token provided` when absent, `401` when invalid) and `requireRole(...roles)` guards separating `user`, `moderator`, and `admin` privileges.
3. **Secure Notes CRUD API**: Owner-scoped `POST`, `GET`, `PUT`, and `DELETE` operations under `/api/notes` returning 24-hex `_id` document identifiers and ISO timestamps (`createdAt`, `updatedAt`).
4. **Real-Time Socket.IO Communication**: JWT-authenticated WebSocket handshakes, dynamic room joining (`general`, `web-dev-3`, `lab-help`), live message broadcasts, typing indicators, and persistent room history.
5. **Event-Driven Architecture (`EventEmitter`)**: Custom `AppEventBus` (`node:events`) recording lifecycle events (`user:*`, `note:*`, `chat:*`) into SQLite and pushing real-time notifications over Socket.IO.

Verified through **6 end-to-end automated integration tests** (`npm test`, `6/6` passing) and live headless Chrome verification across authentication, Notes CRUD, RBAC, and Socket.IO chat.

---

## 2. System Architecture & Allowed Library Compliance

SecureConnect separates responsibilities cleanly across `src/config/`, `src/models/`, `src/controllers/`, `src/middleware/`, `src/routes/`, `src/events/`, and `src/sockets/`, with `server.js` bootstrapping HTTP and Socket.IO on port `5000`:

1. **Client Layer (`public/`)**: Pure vanilla HTML, CSS, and browser JavaScript served via `express.static`. No external frontend frameworks or unauthorized npm packages are introduced.
2. **API & Socket Layer (`src/`)**: Express REST routers (`/api/auth`, `/api/notes`, `/api/protected`) paired with `initChatSocket` (`socket.io`) sharing the same `http.Server` instance.
3. **Data & Event Layer (`node:sqlite` + `EventEmitter`)**: Relational SQLite via Node v24's built-in `DatabaseSync` (`PRAGMA foreign_keys = ON`, WAL journaling) combined with `AppEventBus`.

---

## 3. Database Schema (4 Relational Tables)

Defined in [`src/config/schema.sql`](src/config/schema.sql):

| Table | Purpose | Key Constraints & Relations |
| :--- | :--- | :--- |
| `users` | Accounts, `bcrypt` hashes & RBAC roles | `id` 24-hex PK, `username` UNIQUE, `email` UNIQUE, `role IN ('user','moderator','admin')` |
| `notes` | Personal user notes | `id` 24-hex PK, `FK owner_id -> users(id) ON DELETE CASCADE`, indexed by `(owner_id, created_at)` |
| `chat_messages` | Persistent room chat history | `id` 24-hex PK, `FK sender_id -> users(id) ON DELETE CASCADE`, indexed by `(room, created_at)` |
| `event_logs` | `EventEmitter` audit trail | `id` AUTOINCREMENT PK, `FK actor_id -> users(id) ON DELETE SET NULL`, `details_json` |

---

## 4. Authentication, RBAC & API Design

- **Custom Zero-Dependency Cookie Parsing**: `src/middleware/authMiddleware.js` parses raw `Cookie` headers without adding `cookie-parser`, allowing `Cookie: token=<jwt>` (as shown in the Lab 4 Postman figures) alongside `Authorization: Bearer <jwt>`.
- **Privilege Escalation Prevention**: `POST /api/auth/signup` rejects any non-`'user'` role with `403 Forbidden`; role upgrades happen exclusively through admin-guarded `PATCH /api/protected/admin/users/:id/role`.
- **Strict Ownership Isolation**: `assertNoteAccess` in `noteController.js` ensures only the note's `owner` (or an `admin`) can read, modify, or delete a note.

---

## 5. Verification & Rubric Alignment (2.5 Marks)

### Automated Integration Suite (`tests/api.test.js`)
Executed via `node --test` against an in-memory SQLite database, real Express HTTP server, and native Node 24 WebSocket Engine.IO v4 handshake client: **6/6 test suites passing (0 failed)** in `<1s`.

### Rubric Self-Check

| Rubric Criterion | Marks | Implemented Evidence |
| :--- | :--- | :--- |
| **Functionality** | 1.5 | `bcrypt` signup/login, JWT Cookie & Bearer auth, RBAC (`user`/`moderator`/`admin`), Notes CRUD, Socket.IO room chat, `EventEmitter` persistence & live push |
| **API Design** | 0.5 | RESTful `/api/auth`, `/api/notes`, `/api/protected` routes, proper status codes (`201`, `200`, `400`, `401`, `403`, `404`, `409`), clean JSON responses matching Lab 4 spec |
| **Clean Code** | 0.5 | Modular MVC + events/sockets layout, shallow helpers (`assertNoteAccess`, `persistAndNotify`), `.env.example`, zero unauthorized packages, 6/6 automated tests |
| **Total** | **2.5** | All Lab 4 requirements verified end-to-end |

---

## 6. Viva Preparation (Quick Q&A)

1. **Why use `bcrypt` instead of SHA-256 for password storage?**
   SHA-256 is designed to be fast, making brute-force attacks easy with GPUs. `bcrypt` uses an adaptive cost factor (`10` salt rounds) and embeds a unique per-user random salt, making offline cracking computationally expensive.
2. **How does the server verify authentication for both browser cookies and API clients?**
   `extractTokenFromHeaders` in `authMiddleware.js` checks `Authorization: Bearer <token>` first and falls back to parsing `token=<jwt>` from `req.headers.cookie`, returning `403 { message: 'No token provided' }` when neither exists.
3. **How is Socket.IO secured against unauthorized connections?**
   `io.use(...)` intercepts every WebSocket handshake, extracts the JWT from `socket.handshake.auth.token` or request headers/cookies, verifies it via `verifyTokenAndLoadUser`, and rejects unauthenticated sockets before `connection` fires.
4. **What role does Node.js `EventEmitter` play in this architecture?**
   Controllers and socket handlers stay decoupled from logging/notification side effects by emitting domain events (`note:created`, `user:login`, `chat:message`) onto `AppEventBus`, whose listeners persist `event_logs` and notify live Socket.IO rooms.

---

## 7. Originality Declaration

I declare that this Lab 4 assignment (**SecureConnect**) and accompanying report were created, tested, and verified for **Web Dev III** under the guidance of **Prof. Pratik Raj Verma**, and I can trace and explain the database schema, JWT/RBAC middleware, Notes API, Socket.IO handlers, and `EventEmitter` bus submitted.

- **Student Name**: Vansh Negi
- **Roll Number**: 2501730158
