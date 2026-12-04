"""
Visual Asset Generator for SecureConnect (Web Dev III — Lab 4)
===============================================================
Generates architecture, ER schema, event-driven workflow diagrams,
and a terminal capture of the automated integration test suite.

Run:  python3 docs/generate_visuals.py
"""

from __future__ import annotations

import os
import subprocess

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch
from PIL import Image, ImageDraw, ImageFont

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIG_DIR = os.path.join(BASE_DIR, "docs", "figures")
os.makedirs(FIG_DIR, exist_ok=True)


def draw_architecture_diagram() -> None:
    fig, ax = plt.subplots(figsize=(11.2, 5.4))
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 6.2)
    ax.axis("off")

    ax.text(
        6.0, 5.85,
        "SecureConnect (Lab 4) — Event-Driven Full-Stack Architecture",
        ha="center", va="center", fontsize=13, fontweight="bold", color="#16202A",
    )

    tiers = [
        (
            0.35, 3.1, 3.45, 2.3, "#FAF9F6", "#1D4E4E",
            "1. Client Layer (Express Static)",
            "• Zero-dependency HTML/CSS/JS UI\n"
            "• Signup & Login (httpOnly Cookie)\n"
            "• Personal Notes CRUD Workspace\n"
            "• Socket.IO Room Chat & Typing\n"
            "• RBAC Tester & Live Activity Feed",
        ),
        (
            4.28, 3.1, 3.45, 2.3, "#F0FDF4", "#15803D",
            "2. API & Socket Layer (Express)",
            "• Port 5000 HTTP + Socket.IO Server\n"
            "• bcrypt Password Hashing (10 rounds)\n"
            "• JWT Auth (Cookie + Bearer Header)\n"
            "• RBAC Guards (user/moderator/admin)\n"
            "• Socket.IO JWT Handshake Auth",
        ),
        (
            8.2, 3.1, 3.45, 2.3, "#EFF6FF", "#1D4ED8",
            "3. Persistence & Event Bus",
            "• Node.js EventEmitter (appEvents.js)\n"
            "• Built-in SQLite (node:sqlite WAL)\n"
            "• 4 Tables: users, notes,\n"
            "  chat_messages, event_logs\n"
            "• 24-hex ObjectId-style Keys",
        ),
    ]

    for x, y, w, h, fc, ec, title, desc in tiers:
        ax.add_patch(
            FancyBboxPatch(
                (x, y), w, h,
                boxstyle="round,pad=0.06,rounding_size=0.16",
                fc=fc, ec=ec, lw=1.8,
            )
        )
        ax.text(
            x + w / 2, y + h - 0.34, title,
            ha="center", va="center", fontsize=9.3, fontweight="bold", color="#16202A",
        )
        ax.text(
            x + 0.16, y + 0.96, desc,
            ha="left", va="center", fontsize=8.0, color="#334155", linespacing=1.42,
        )

    for x1, x2 in [(3.86, 4.22), (7.79, 8.14)]:
        ax.add_patch(
            FancyArrowPatch(
                (x1, 4.25), (x2, 4.25),
                arrowstyle="<|-|>", mutation_scale=14, lw=1.7, color="#334155",
            )
        )

    boxes = [
        (
            0.35, 0.55, 5.45, 1.9, "#FEF3C7", "#B45309",
            "Stateless JWT + Role-Based Access Control",
            "• Missing token -> 403 { message: 'No token provided' }\n"
            "• Invalid/expired JWT -> 401; wrong role -> 403\n"
            "• Notes strictly scoped by owner_id (admin override on /admin/all)",
        ),
        (
            6.2, 0.55, 5.4, 1.9, "#F1F5F9", "#475569",
            "Node.js EventEmitter + Socket.IO Bridge",
            "• Domain events: user:*, note:*, chat:joined, chat:message\n"
            "• Listeners persist audit trail to event_logs automatically\n"
            "• Pushes live activityEvent / adminEvent to connected sockets",
        ),
    ]
    for x, y, w, h, fc, ec, title, desc in boxes:
        ax.add_patch(
            FancyBboxPatch(
                (x, y), w, h,
                boxstyle="round,pad=0.06,rounding_size=0.16",
                fc=fc, ec=ec, lw=1.6,
            )
        )
        ax.text(
            x + w / 2, y + h - 0.32, title,
            ha="center", va="center", fontsize=9.6, fontweight="bold", color="#16202A",
        )
        ax.text(
            x + 0.16, y + 0.72, desc,
            ha="left", va="center", fontsize=8.0, color="#334155", linespacing=1.42,
        )

    out = os.path.join(FIG_DIR, "fig_architecture.png")
    fig.savefig(out, dpi=220, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def draw_er_diagram() -> None:
    fig, ax = plt.subplots(figsize=(11.2, 5.6))
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 6.0)
    ax.axis("off")

    ax.text(
        6.0, 5.65,
        "Database Schema (SQLite with PRAGMA foreign_keys = ON)",
        ha="center", va="center", fontsize=13, fontweight="bold", color="#16202A",
    )

    tables = [
        (
            0.5, 2.2, 3.3, 2.7, "#1D4E4E", "users",
            "PK  id (24-hex TEXT)\n"
            "UQ  username TEXT\n"
            "UQ  email TEXT\n"
            "    password_hash (bcrypt)\n"
            "    role (user|mod|admin)\n"
            "    is_active INTEGER\n"
            "    created_at, updated_at",
        ),
        (
            4.55, 3.35, 3.25, 2.0, "#1D4ED8", "notes",
            "PK  id (24-hex TEXT)\n"
            "    title TEXT\n"
            "    content TEXT\n"
            "FK  owner_id -> users(id)\n"
            "    created_at, updated_at",
        ),
        (
            4.55, 0.55, 3.25, 2.05, "#B45309", "chat_messages",
            "PK  id (24-hex TEXT)\n"
            "    room TEXT (general/...)\n"
            "FK  sender_id -> users(id)\n"
            "    sender_username, role\n"
            "    message, created_at",
        ),
        (
            8.35, 1.9, 3.2, 2.5, "#334155", "event_logs",
            "PK  id AUTOINCREMENT\n"
            "    event_name TEXT\n"
            "FK  actor_id -> users(id)\n"
            "    actor_username TEXT\n"
            "    entity_type, entity_id\n"
            "    details_json, created_at",
        ),
    ]

    for x, y, w, h, hdr_col, title, body in tables:
        ax.add_patch(
            FancyBboxPatch(
                (x, y), w, h,
                boxstyle="round,pad=0.04,rounding_size=0.12",
                fc="#FFFFFF", ec="#CBD5E1", lw=1.4,
            )
        )
        ax.add_patch(
            FancyBboxPatch(
                (x, y + h - 0.42), w, 0.42,
                boxstyle="round,pad=0.04,rounding_size=0.12",
                fc=hdr_col, ec=hdr_col, lw=1.0,
            )
        )
        ax.text(
            x + w / 2, y + h - 0.21, title,
            ha="center", va="center", fontsize=9.6, fontweight="bold", color="white",
        )
        ax.text(
            x + 0.15, y + (h - 0.42) / 2, body,
            ha="left", va="center", fontsize=8.0, color="#1E293B", family="monospace", linespacing=1.4,
        )

    edges = [
        ((3.85, 4.25), (4.5, 4.25), "arc3,rad=0.0"),    # users -> notes
        ((3.85, 2.45), (4.5, 1.75), "arc3,rad=0.0"),    # users -> chat_messages
        ((3.85, 2.98), (8.3, 2.98), "arc3,rad=0.0"),    # users -> event_logs cleanly between notes & chat_messages
    ]
    for p1, p2, conn in edges:
        ax.add_patch(
            FancyArrowPatch(p1, p2, connectionstyle=conn, arrowstyle="-|>", mutation_scale=13, lw=1.5, color="#475569")
        )

    out = os.path.join(FIG_DIR, "fig_er_schema.png")
    fig.savefig(out, dpi=220, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def draw_workflow_diagram() -> None:
    fig, ax = plt.subplots(figsize=(11.2, 4.0))
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 4.2)
    ax.axis("off")

    ax.text(
        6.0, 3.85,
        "End-to-End Authentication, Protected Notes API & Event-Driven Socket.IO Flow",
        ha="center", va="center", fontsize=12.2, fontweight="bold", color="#16202A",
    )

    steps = [
        (0.3, 1.0, 2.0, 2.2, "#ECFDF5", "#1D4E4E", "1. Signup/Login", "bcrypt hashes\npassword; Login\nissues JWT Cookie\n& Bearer token"),
        (2.65, 1.0, 2.0, 2.2, "#EFF6FF", "#1D4ED8", "2. Auth & RBAC", "requireAuth parses\nCookie / Bearer;\nrequireRole checks\nuser/mod/admin"),
        (5.0, 1.0, 2.0, 2.2, "#FEF3C7", "#B45309", "3. Notes CRUD", "Owner-scoped\nGET/POST/PUT/DEL\nwith 24-hex _id &\ntimestamps"),
        (7.35, 1.0, 2.0, 2.2, "#FFF1F2", "#BE123C", "4. Socket.IO Chat", "JWT handshake auth;\njoinRoom & live\nbroadcasts persisted\nto SQLite"),
        (9.7, 1.0, 2.0, 2.2, "#F8FAFC", "#334155", "5. EventEmitter", "AppEventBus logs\nevery event to DB &\npushes live alerts\nto clients"),
    ]

    for x, y, w, h, fc, ec, title, desc in steps:
        ax.add_patch(
            FancyBboxPatch(
                (x, y), w, h,
                boxstyle="round,pad=0.05,rounding_size=0.14",
                fc=fc, ec=ec, lw=1.7,
            )
        )
        ax.text(x + w / 2, y + h - 0.34, title, ha="center", va="center", fontsize=9.5, fontweight="bold", color="#16202A")
        ax.text(x + w / 2, y + 0.9, desc, ha="center", va="center", fontsize=8.1, color="#334155", linespacing=1.38)

    for x1, x2 in [(2.34, 2.61), (4.69, 4.96), (7.04, 7.31), (9.39, 9.66)]:
        ax.add_patch(
            FancyArrowPatch((x1, 2.1), (x2, 2.1), arrowstyle="-|>", mutation_scale=14, lw=1.7, color="#334155")
        )

    out = os.path.join(FIG_DIR, "fig_workflow.png")
    fig.savefig(out, dpi=220, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def render_terminal_capture(title: str, lines: list[str], out_name: str) -> None:
    font_path = "/System/Library/Fonts/Menlo.ttc"
    if not os.path.exists(font_path):
        font_path = "/System/Library/Fonts/Monaco.ttf"
    try:
        font = ImageFont.truetype(font_path, 15)
        title_font = ImageFont.truetype(font_path, 14)
    except Exception:
        font = ImageFont.load_default()
        title_font = font

    pad_x, pad_y = 24, 52
    line_h = 22
    max_chars = max((len(l) for l in lines), default=60)
    width = max(860, min(1180, pad_x * 2 + max_chars * 9 + 30))
    height = pad_y + len(lines) * line_h + 24

    img = Image.new("RGB", (width, height), "#0F172A")
    draw = ImageDraw.Draw(img)

    draw.rectangle([(0, 0), (width, 36)], fill="#1E293B")
    for idx, col in enumerate(["#EF4444", "#F59E0B", "#10B981"]):
        cx = 20 + idx * 20
        draw.ellipse([(cx - 6, 12), (cx + 6, 24)], fill=col)
    draw.text((88, 10), title, fill="#CBD5E1", font=title_font)

    y = pad_y
    for line in lines:
        safe_line = line.replace("ℹ", "[i]").replace("✔", "[OK]").replace("▶", ">")
        color = "#E2E8F0"
        if "[OK]" in safe_line or "pass 6" in safe_line:
            color = "#4ADE80"
        elif safe_line.strip().startswith(">") or safe_line.startswith("$"):
            color = "#38BDF8"
        elif safe_line.strip().startswith("[i]"):
            color = "#94A3B8"
        draw.text((pad_x, y), safe_line, fill=color, font=font)
        y += line_h

    img.save(os.path.join(FIG_DIR, out_name))


def capture_test_terminal() -> None:
    test_proc = subprocess.run(
        ["npm", "--prefix", BASE_DIR, "test"],
        capture_output=True, text=True, check=True,
    )

    lines = ["$ npm test  (SecureConnect Lab 4 Integration Suite — node:test)"]
    for raw in test_proc.stdout.splitlines():
        clean = raw.replace("\r", "").strip("\n")
        if clean:
            lines.append(clean[:118])

    render_terminal_capture(
        "Terminal — npm test (6/6 passing)",
        lines,
        "screen_tests.png",
    )


if __name__ == "__main__":
    draw_architecture_diagram()
    draw_er_diagram()
    draw_workflow_diagram()
    capture_test_terminal()
    print("Generated figures in:", FIG_DIR)
