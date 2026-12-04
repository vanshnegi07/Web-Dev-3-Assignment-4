# SecureConnect — Web Dev III Lab 4

A secure, event-driven backend and real-time communication platform built for **Web Dev III (Unit 4 — Lab 4)** at K.R. Mangalam University under **Prof. Pratik Raj Verma**.

**Student:** Vansh Negi (`2501730158`)  
**Reports:** [PDF Report](WebDev3_Assignment4_Report_Vansh_Negi.pdf) · [Word Report (.docx)](WebDev3_Assignment4_Report_Vansh_Negi.docx) · [Markdown Report](REPORT.md)

---

## What It Implements

Built strictly within the Lab 4 allowed stack (`Node.js`, `Express.js`, `jsonwebtoken`, `bcrypt`, `dotenv`, `Socket.IO`, and Node's built-in `node:sqlite` + `EventEmitter` — with zero pre-built auth or chat starter kits):

- **Signup & Login with `bcrypt`**: Passwords are salted and hashed (`10` rounds via native `bcrypt`) before persisting to SQLite, and `password_hash` is stripped from all API payloads. Public signup rejects `'admin'` role escalation (`403`).
- **Stateless JWT Auth (`Cookie` + `Bearer`)**: Login issues a signed HMAC-SHA256 JWT stored in an `httpOnly` `token` cookie and returned in JSON. Protected endpoints reject missing tokens with `403 { "message": "No token provided" }` and invalid/expired tokens with `401`.
- **Role-Based Access Control (RBAC)**: `requireRole(...roles)` enforces `user`, `moderator`, and `admin` permissions across `/api/protected/*` and `/api/notes/admin/all`.
- **Secure Notes CRUD API**: Full `POST`, `GET`, `PUT`, and `DELETE` endpoints under `/api/notes`, using 24-character hex `_id` keys, ISO timestamps, and strict per-owner access checks (`403` on cross-user access).
- **Real-Time Socket.IO Room Chat**: Authenticates WebSocket handshakes with JWT, joins rooms (`general`, `web-dev-3`, `lab-help`), loads room history from SQLite, broadcasts messages and typing indicators, and logs console activity cleanly.
- **Node.js `EventEmitter` Domain Bus**: `src/events/appEvents.js` subscribes to `user:*`, `note:*`, and `chat:*` events, persists structured audit entries to `event_logs`, and pushes live activity updates over Socket.IO.

![SecureConnect Architecture](docs/figures/fig_architecture.png)

---

## Tech Stack & Allowed Libraries

- **Runtime & Framework**: Node.js `v24`, Express `v4` (`express.static` serves the zero-dependency vanilla HTML/CSS/JS demo client in `public/`)
- **Security**: `bcrypt` (password hashing), `jsonwebtoken` (stateless JWT), custom zero-dependency cookie parser
- **Real-Time & Events**: `socket.io` (WebSockets/rooms), `node:events` (`EventEmitter`)
- **Configuration & Database**: `dotenv`, built-in `node:sqlite` (`PRAGMA foreign_keys = ON`, WAL mode)
- **Verification**: `node --test` integration suite (`6/6` passing), plus Python `.docx` and `.pdf` report builders

---

## Folder Structure

```text
Web-Dev-3-Assignment-4/
├── server.js                                  # Entrypoint (DB init, EventEmitter listeners, HTTP + Socket.IO on PORT 5000)
├── package.json                               # Only allowed Lab 4 dependencies
├── .env.example                               # PORT=5000, JWT_SECRET, JWT_EXPIRES_IN, DB_PATH
├── REPORT.md                                  # Complete Lab 4 technical report (Markdown)
├── WebDev3_Assignment4_Report_Vansh_Negi.docx # Formatted Word report
├── WebDev3_Assignment4_Report_Vansh_Negi.pdf  # Formatted PDF report
├── build_docx_report.py                       # Pure-Python OOXML .docx builder
├── build_pdf_report.py                        # Headless Chrome .pdf builder
├── docs/
│   ├── generate_visuals.py                    # Generates architecture, ER, workflow & test PNGs
│   └── figures/                               # Embedded diagrams & screenshots
├── public/                                    # Vanilla HTML/CSS/JS interactive test UI
│   ├── index.html
│   ├── styles.css
│   └── app.js
├── src/
│   ├── app.js                                 # Express app setup
│   ├── config/                                # env.js, db.js, schema.sql (4 tables)
│   ├── controllers/                           # authController, noteController, protectedController
│   ├── events/                                # appEvents.js (Node.js EventEmitter bus)
│   ├── middleware/                            # authMiddleware (JWT + RBAC), errorMiddleware
│   ├── models/                                # userModel, noteModel, chatModel, eventLogModel
│   ├── routes/                                # authRoutes, noteRoutes, protectedRoutes
│   ├── sockets/                               # chatSocket.js (Socket.IO + JWT handshake)
│   └── utils/                                 # httpError.js, id.js, seed.js, seedCli.js
└── tests/
    └── api.test.js                            # 6 end-to-end HTTP, RBAC, Notes, Socket.IO & EventEmitter tests
```

---

## Running Locally

### 1. Install Dependencies & Configure Environment
```bash
npm install
cp .env.example .env
```
> **macOS note:** If AirPlay Receiver occupies port `5000`, set `PORT=5050` in `.env` or run `PORT=5050 node server.js`.

### 2. Start the Server
SQLite tables and demo accounts seed automatically on first run:
```bash
node server.js
# or: npm run dev
```
- **Interactive Web App**: `http://localhost:5000`
- **Health Check**: `http://localhost:5000/api/health`

To reset the database back to fresh demo data:
```bash
npm run seed -- --reset
```

### 3. Run Automated Tests
```bash
npm test
```

---

## Demo Accounts

| Role | Username | Email | Password |
| :--- | :--- | :--- | :--- |
| **Admin** | `admin` | `admin@secureconnect.edu` | `Admin@123` |
| **User** | `aditi` | `aditi@secureconnect.edu` | `Password@123` |
| **User** | `rohan` | `rohan@secureconnect.edu` | `Password@123` |

---

## REST API & Socket.IO Reference

| Group | Endpoint / Event | Access | Behavior |
| :--- | :--- | :--- | :--- |
| **Auth** | `POST /api/auth/signup` | Public | Registers `user` with `bcrypt` hash; returns `201` `{ message, id, username, email }`. |
| **Auth** | `POST /api/auth/login` | Public | Verifies `bcrypt` password; sets `httpOnly` `token` cookie + returns JWT. |
| **Auth** | `POST /api/auth/logout` · `GET /api/auth/me` | Public / Auth | Clears auth cookie; returns authenticated user profile. |
| **Notes** | `GET /api/notes` · `POST /api/notes` | Auth | Lists or creates owner-scoped notes (`403 No token provided` if unauthenticated). |
| **Notes** | `GET / PUT / DELETE /api/notes/:id` | Owner / Admin | Enforces note ownership (`403` for other users, `404` if missing). |
| **Notes** | `GET /api/notes/admin/all` | Admin | Lists all notes across users with owner metadata (RBAC check). |
| **RBAC** | `GET /api/protected/profile` | Auth | Returns current user + personal note count. |
| **RBAC** | `GET /api/protected/events` | Mod, Admin | Returns persisted `EventEmitter` logs. |
| **RBAC** | `GET /api/protected/admin` · `PATCH .../role` | Admin | System metrics, user list, event trail, and role promotion/demotion. |
| **Socket.IO** | `joinRoom`, `chatMessage`, `typing` | JWT Handshake | Real-time room chat with SQLite history & `EventEmitter` audit bridge. |
