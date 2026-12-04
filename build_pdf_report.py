"""
HTML + Headless Chrome PDF Lab 4 Report Builder
===============================================
Generates WebDev3_Assignment4_Report_Vansh_Negi.pdf with crisp typography,
tables, embedded diagrams, live UI screenshots, test captures, and source appendices.

Run:  python3 build_pdf_report.py
"""

from __future__ import annotations

import base64
import html
import os
import subprocess

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FIG_DIR = os.path.join(BASE_DIR, "docs", "figures")
PDF_PATH = os.path.join(BASE_DIR, "WebDev3_Assignment4_Report_Vansh_Negi.pdf")
CHROME_BIN = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"


def img_tag(filename: str, caption: str, max_w: str = "92%") -> str:
    path = os.path.join(FIG_DIR, filename)
    with open(path, "rb") as f:
        b64 = base64.b64encode(f.read()).decode("ascii")
    return (
        f'<figure style="text-align:center; margin:14px auto; break-inside:avoid;">'
        f'<img src="data:image/png;base64,{b64}" style="max-width:{max_w}; height:auto; border:1px solid #E2DFD7; border-radius:6px;" />'
        f'<figcaption style="font-size:9.2pt; color:#5A6572; font-style:italic; margin-top:5px;">{html.escape(caption)}</figcaption>'
        f'</figure>'
    )


def make_table(headers: list[str], rows: list[list[str]]) -> str:
    ths = "".join(f"<th>{html.escape(h)}</th>" for h in headers)
    trs = []
    for r in rows:
        tds = "".join(f"<td>{html.escape(str(c))}</td>" for c in r)
        trs.append(f"<tr>{tds}</tr>")
    return f"<table><thead><tr>{ths}</tr></thead><tbody>{''.join(trs)}</tbody></table>"


def code_block(title: str, rel_path: str) -> str:
    with open(os.path.join(BASE_DIR, rel_path), encoding="utf-8") as f:
        src = html.escape(f.read())
    return (
        f'<div class="appendix-file">'
        f'<h3>{html.escape(title)}</h3>'
        f'<pre><code>{src}</code></pre>'
        f'</div>'
    )


def build_html() -> str:
    meta_tbl = make_table(
        ["Field", "Details"],
        [
            ["Course Name", "Web Dev III — Full-Stack Web Development (Unit 4)"],
            ["Programme", "B.Tech CSE & Specializations"],
            ["Faculty / Professor", "Prof. Pratik Raj Verma"],
            ["Student Name", "Vansh Negi"],
            ["Roll Number", "2501730158"],
            ["Assignment", "Lab 4 — Secure Connect & Communication Platform (SecureConnect)"],
            ["Maximum Marks", "2.5 Marks"],
            ["Technology Stack", "Node.js v24, Express.js, jsonwebtoken, bcrypt, dotenv, Socket.IO, SQLite (node:sqlite), EventEmitter"],
        ],
    )

    schema_tbl = make_table(
        ["Table", "Core Columns", "Key Constraints & Integrity Rules"],
        [
            ["users", "id, username, email, password_hash, role, is_active, created_at", "username & email UNIQUE; role IN (user, moderator, admin)"],
            ["notes", "id, title, content, owner_id, created_at, updated_at", "FK owner_id -> users(id) ON DELETE CASCADE; indexed by owner"],
            ["chat_messages", "id, room, sender_id, sender_username, sender_role, message", "FK sender_id -> users(id) ON DELETE CASCADE; indexed by room"],
            ["event_logs", "id, event_name, actor_id, actor_username, entity_id, details_json", "AUTOINCREMENT PK; FK actor_id -> users(id) ON DELETE SET NULL"],
        ],
    )

    api_tbl = make_table(
        ["Method & Endpoint", "Access Control", "Purpose & Validation Rules"],
        [
            ["POST /api/auth/signup", "Public", "Hashes password with bcrypt; blocks admin self-signup (403); returns 201 { message, id, username, email }."],
            ["POST /api/auth/login", "Public", "Verifies bcrypt hash; sets httpOnly token cookie and returns signed JWT + sanitized user."],
            ["POST /api/auth/logout & GET /me", "Public / Auth", "Clears token cookie; returns authenticated req.user payload."],
            ["GET / POST /api/notes", "Authenticated", "Lists or creates owner-scoped notes (403 No token provided when unauthenticated)."],
            ["GET / PUT / DELETE /api/notes/:id", "Owner / Admin", "Reads, updates, or deletes a specific note; returns 403 for non-owners, 404 if missing."],
            ["GET /api/notes/admin/all", "Admin only", "Lists all notes across all users with owner metadata (RBAC check)."],
            ["GET /api/protected/profile", "Authenticated", "Returns user profile and personal note count."],
            ["GET /api/protected/events", "Mod, Admin", "Returns persisted Node.js EventEmitter audit logs."],
            ["GET /api/protected/admin & PATCH .../role", "Admin only", "System metrics, user roster, and role promotion/demotion."],
        ],
    )

    demo_tbl = make_table(
        ["Role", "Username", "Email", "Password"],
        [
            ["Admin", "admin", "admin@secureconnect.edu", "Admin@123"],
            ["User", "aditi", "aditi@secureconnect.edu", "Password@123"],
            ["User", "rohan", "rohan@secureconnect.edu", "Password@123"],
        ],
    )

    rubric_tbl = make_table(
        ["Rubric Criterion", "Marks", "Implemented & Verified Evidence"],
        [
            ["Functionality", "1.5", "bcrypt signup/login, JWT cookie & Bearer auth, RBAC, Notes CRUD, Socket.IO room chat, EventEmitter"],
            ["API Design", "0.5", "Clean REST routes (/api/auth, /api/notes, /api/protected), accurate 201/401/403/404/409 responses"],
            ["Clean Code", "0.5", "Modular MVC + events/sockets structure, zero unauthorized libraries, 6/6 automated tests"],
            ["Total", "2.5", "All Lab 4 requirements verified end-to-end"],
        ],
    )

    viva_tbl = make_table(
        ["Expected Viva Question", "Concise Technical Answer"],
        [
            [
                "Why use bcrypt instead of SHA-256 for passwords?",
                "bcrypt uses an adaptive cost factor (10 salt rounds) and per-user random salt, making brute-force attacks slow even on GPUs.",
            ],
            [
                "How does the API support both Postman cookies and Bearer tokens?",
                "extractTokenFromHeaders checks Authorization: Bearer <token> first and falls back to parsing token=<jwt> from Cookie headers.",
            ],
            [
                "How are Socket.IO connections authenticated?",
                "io.use(...) extracts and verifies the JWT from socket.handshake.auth.token or headers before allowing connection.",
            ],
            [
                "What is the role of Node.js EventEmitter in Lab 4?",
                "AppEventBus decouples controllers/sockets from side effects by persisting event_logs and pushing live Socket.IO notifications.",
            ],
        ],
    )

    appendices_html = "\n".join(
        [
            code_block("Appendix A: Database Schema — src/config/schema.sql", "src/config/schema.sql"),
            code_block("Appendix B: Auth & RBAC Middleware — src/middleware/authMiddleware.js", "src/middleware/authMiddleware.js"),
            code_block("Appendix C: EventEmitter Bus — src/events/appEvents.js", "src/events/appEvents.js"),
        ]
    )

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<title>Web Dev III Lab 4 Report — Vansh Negi</title>
<style>
  @page {{
    size: A4;
    margin: 18mm 16mm 18mm 16mm;
    @bottom-center {{
      content: "Web Dev III Lab 4 — SecureConnect | Vansh Negi (2501730158)   |   Page " counter(page) " of " counter(pages);
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
      font-size: 8.5pt;
      color: #64748b;
    }}
  }}
  body {{
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
    font-size: 10.2pt;
    line-height: 1.5;
    color: #16202A;
    margin: 0;
  }}
  .cover-header {{
    text-align: center;
    padding: 8px 0 14px 0;
    border-bottom: 2px solid #1D4E4E;
    margin-bottom: 16px;
  }}
  .cover-header .univ {{ font-size: 12.5pt; font-weight: 700; color: #334155; }}
  .cover-header .course {{ font-size: 10.5pt; color: #5A6572; margin-top: 2px; }}
  .cover-header .title {{ font-size: 22pt; font-weight: 800; color: #1D4E4E; letter-spacing: 0.6px; margin: 10px 0 4px 0; }}
  .cover-header .subtitle {{ font-size: 10pt; color: #475569; }}

  h1 {{
    font-size: 14pt;
    color: #1D4E4E;
    border-bottom: 1px solid #cbd5e1;
    padding-bottom: 4px;
    margin-top: 20px;
    page-break-after: avoid;
  }}
  h2 {{
    font-size: 11.5pt;
    color: #16202A;
    margin-top: 14px;
    page-break-after: avoid;
  }}
  h3 {{
    font-size: 10.5pt;
    color: #1D4E4E;
    margin: 12px 0 6px 0;
    page-break-after: avoid;
  }}
  p {{ margin: 6px 0 9px 0; }}
  ul {{ margin: 4px 0 10px 0; padding-left: 20px; }}
  li {{ margin-bottom: 4px; }}
  code {{
    font-family: "Menlo", "SF Mono", "Courier New", monospace;
    font-size: 8.8pt;
    background: #F1F5F9;
    padding: 1px 4px;
    border-radius: 3px;
  }}
  pre {{
    background: #F8FAFC;
    border: 1px solid #E2E8F0;
    border-radius: 5px;
    padding: 8px 10px;
    font-family: "Menlo", "SF Mono", "Courier New", monospace;
    font-size: 7.4pt;
    line-height: 1.35;
    white-space: pre-wrap;
    word-break: break-word;
    margin: 6px 0 12px 0;
  }}
  pre code {{ background: transparent; padding: 0; font-size: inherit; }}
  table {{
    width: 100%;
    border-collapse: collapse;
    margin: 8px 0 14px 0;
    font-size: 9pt;
    page-break-inside: auto;
  }}
  tr {{ page-break-inside: avoid; }}
  th {{
    background: #1D4E4E;
    color: #ffffff;
    text-align: left;
    padding: 6px 8px;
    font-weight: 600;
    border: 1px solid #1D4E4E;
  }}
  td {{
    padding: 5px 8px;
    border: 1px solid #cbd5e1;
    vertical-align: top;
  }}
  tbody tr:nth-child(even) td {{ background: #F8FAFC; }}
  .toc {{
    background: #FAF9F6;
    border: 1px solid #E2DFD7;
    border-radius: 6px;
    padding: 10px 16px;
    margin-top: 12px;
  }}
  .toc ol {{ margin: 4px 0; padding-left: 18px; }}
  .toc li {{ margin-bottom: 3px; font-size: 9.8pt; }}
  .page-break {{ page-break-before: always; }}
  .sig-box {{
    border: 1px solid #94a3b8;
    background: #FAF9F6;
    border-radius: 6px;
    padding: 12px 14px;
    margin-top: 12px;
    break-inside: avoid;
  }}
  .appendix-file {{ page-break-before: always; }}
</style>
</head>
<body>

  <div class="cover-header">
    <div class="univ">K.R. Mangalam University, Gurugram, Haryana</div>
    <div class="course">Lab 4 Assignment Report &mdash; Web Dev III (Unit 4)</div>
    <div class="title">SECURECONNECT</div>
    <div class="subtitle">Secure Connect &amp; Communication Platform &bull; Express + JWT + bcrypt + Socket.IO + EventEmitter</div>
  </div>

  {meta_tbl}

  <div class="toc">
    <h2 style="margin-top:0;">Contents</h2>
    <ol>
      <li>Executive Summary &amp; Lab Objectives</li>
      <li>System Architecture &amp; Allowed Library Compliance</li>
      <li>Database Design (4-Table SQLite Schema)</li>
      <li>Authentication, RBAC &amp; Protected Notes REST API</li>
      <li>Real-Time Socket.IO Chat &amp; Node.js EventEmitter Workflow</li>
      <li>Automated Testing &amp; Rubric Mapping (2.5 Marks)</li>
      <li>Viva Preparation (Q&amp;A) &amp; Originality Declaration</li>
      <li>Appendices A&ndash;C: Schema, Auth Middleware &amp; EventEmitter Bus</li>
    </ol>
  </div>

  <div class="page-break"></div>

  <h1>1. Executive Summary &amp; Lab Objectives</h1>
  <p>
    Lab 4 focuses on building a secure, real-time server-side application without pre-built authentication boilerplates
    or chat frameworks, restricted strictly to Node.js, Express, <code>jsonwebtoken</code>, <code>bcrypt</code>,
    <code>dotenv</code>, <code>Socket.IO</code>, and a persistence layer. <strong>SecureConnect</strong> satisfies every
    objective across authentication, RBAC, personal Notes CRUD, Socket.IO room messaging, and Node.js <code>EventEmitter</code>.
  </p>
  <ul>
    <li><strong>Password Security (<code>bcrypt</code>):</strong> Salted hashes (10 rounds) stored in SQLite; <code>password_hash</code> is never returned in API responses.</li>
    <li><strong>Stateless JWT Sessions:</strong> Supports both <code>httpOnly</code> cookies (<code>Cookie: token=...</code>) and <code>Authorization: Bearer &lt;token&gt;</code>; returns <code>403 No token provided</code> when absent.</li>
    <li><strong>Role-Based Access Control (RBAC):</strong> <code>requireRole(...)</code> separates <code>user</code>, <code>moderator</code>, and <code>admin</code> routes cleanly.</li>
    <li><strong>Real-Time Socket.IO &amp; EventEmitter:</strong> JWT-authenticated WebSocket handshakes, persistent room chat, and audit event streaming.</li>
  </ul>

  <h1>2. System Architecture &amp; Allowed Library Compliance</h1>
  <p>
    The server bootstraps HTTP and Socket.IO together on port <code>5000</code> in <code>server.js</code>, organizing backend logic
    into modular MVC layers plus <code>events/</code> and <code>sockets/</code>, alongside a zero-dependency vanilla HTML/CSS/JS client in <code>public/</code>.
  </p>
  {img_tag("fig_architecture.png", "Figure 1: SecureConnect Full-Stack Architecture, JWT/RBAC Layer & EventEmitter Bus.")}
  {img_tag("screen_auth.png", "Figure 2: Sign-In & Registration view with Quick Demo Accounts for Admin and Users.", max_w="86%")}

  <h1>3. Database Design (4-Table SQLite Schema)</h1>
  <p>
    Data persistence uses Node.js v24's built-in <code>node:sqlite</code> (<code>DatabaseSync</code>) with
    <code>PRAGMA foreign_keys = ON</code> and WAL journaling, assigning 24-character hex IDs matching MongoDB ObjectId conventions.
  </p>
  {img_tag("fig_er_schema.png", "Figure 3: Relational ER Diagram across users, notes, chat_messages, and event_logs.")}
  {schema_tbl}

  <h1>4. Authentication, RBAC &amp; Protected Notes REST API</h1>
  {api_tbl}

  <h2>4.1 Demo Credentials</h2>
  {demo_tbl}

  <h1>5. Real-Time Socket.IO Chat &amp; Node.js EventEmitter Workflow</h1>
  {img_tag("fig_workflow.png", "Figure 4: End-to-End Authentication, Notes CRUD, Socket.IO & EventEmitter Pipeline.")}
  {img_tag("screen_workspace.png", "Figure 5: Live Workspace showing Notes CRUD, Socket.IO #general chat, RBAC check & EventEmitter feed.", max_w="86%")}

  <h1>6. Automated Testing &amp; Rubric Mapping (2.5 Marks)</h1>
  <p>
    Every route, bcrypt hash, JWT cookie/Bearer extraction, RBAC guard, Note ownership check, Socket.IO WebSocket handshake,
    and EventEmitter record was verified via <code>node --test</code> in <code>tests/api.test.js</code>.
  </p>
  {img_tag("screen_tests.png", "Figure 6: Terminal output confirming 6/6 automated integration tests passing in <1s.", max_w="90%")}
  {rubric_tbl}

  <h1>7. Viva Preparation (Q&amp;A) &amp; Originality Declaration</h1>
  {viva_tbl}

  <h2>Originality Declaration</h2>
  <div class="sig-box">
    <p style="margin-top:0;">
      I declare that this Web Dev III Lab 4 project (<strong>SecureConnect</strong>) and report were built, tested, and verified
      for academic submission under <strong>Prof. Pratik Raj Verma</strong>, and I can explain the database schema,
      JWT/RBAC middleware, Notes API, Socket.IO handlers, and <code>EventEmitter</code> bus submitted.
    </p>
    <p style="margin-bottom:0;">
      <strong>Student Name:</strong> Vansh Negi &nbsp;&nbsp;&nbsp;&nbsp;
      <strong>Roll No.:</strong> 2501730158 &nbsp;&nbsp;&nbsp;&nbsp;
      <strong>Signature:</strong> ______________________
    </p>
  </div>

  {appendices_html}
</body>
</html>
"""


def main() -> None:
    html_str = build_html()
    tmp_html = os.path.join(FIG_DIR, "_report_render.html")
    with open(tmp_html, "w", encoding="utf-8") as f:
        f.write(html_str)

    cmd = [
        CHROME_BIN,
        "--headless=new",
        "--disable-gpu",
        "--no-pdf-header-footer",
        f"--print-to-pdf={PDF_PATH}",
        f"file://{tmp_html}",
    ]
    subprocess.run(cmd, check=True)
    os.remove(tmp_html)
    print(f"Created PDF report: {PDF_PATH}")


if __name__ == "__main__":
    main()
