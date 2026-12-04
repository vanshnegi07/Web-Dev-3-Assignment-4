"""
Pure-Python OOXML (.docx) Lab 4 Report Builder
==============================================
Generates WebDev3_Assignment4_Report_Vansh_Negi.docx for Vansh Negi
(Roll No. 2501730158) — Web Dev III Lab 4 under Prof. Pratik Raj Verma.

Run:  python3 build_docx_report.py
"""

from __future__ import annotations

import os
import zipfile
from xml.sax.saxutils import escape

from PIL import Image

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FIG_DIR = os.path.join(BASE_DIR, "docs", "figures")
DOCX_PATH = os.path.join(BASE_DIR, "WebDev3_Assignment4_Report_Vansh_Negi.docx")

EMU_PER_PX = 9525


class DocxBuilder:
    def __init__(self) -> None:
        self.body_parts: list[str] = []
        self.images: list[tuple[str, str, str]] = []
        self._img_counter = 0

    def add_heading(self, text: str, level: int = 1) -> None:
        styles = {
            0: ("28", "16202A", "240", "120", True),
            1: ("28", "1D4E4E", "280", "100", True),
            2: ("24", "16202A", "200", "80", True),
            3: ("21", "334155", "160", "60", True),
        }
        sz, color, before, after, bold = styles.get(level, styles[2])
        b_xml = "<w:b/>" if bold else ""
        border = (
            '<w:pBdr><w:bottom w:val="single" w:sz="6" w:space="4" w:color="CBD5E1"/></w:pBdr>'
            if level == 1
            else ""
        )
        self.body_parts.append(
            f'<w:p><w:pPr><w:spacing w:before="{before}" w:after="{after}"/>'
            f'<w:keepNext/>{border}</w:pPr>'
            f'<w:r><w:rPr>{b_xml}<w:color w:val="{color}"/><w:sz w:val="{sz}"/>'
            f'<w:szCs w:val="{sz}"/></w:rPr><w:t xml:space="preserve">{escape(text)}</w:t></w:r></w:p>'
        )

    def add_title_block(self) -> None:
        lines = [
            ("K.R. Mangalam University, Gurugram, Haryana", "26", "334155", True),
            ("Lab 4 Assignment Report — Web Dev III (Unit 4)", "22", "5A6572", False),
            ("SECURECONNECT", "40", "1D4E4E", True),
            ("Secure Connect & Communication Platform  •  Express + JWT + bcrypt + Socket.IO + EventEmitter", "19", "475569", False),
        ]
        for txt, sz, col, is_b in lines:
            b_xml = "<w:b/>" if is_b else ""
            self.body_parts.append(
                f'<w:p><w:pPr><w:jc w:val="center"/><w:spacing w:before="80" w:after="80"/></w:pPr>'
                f'<w:r><w:rPr>{b_xml}<w:color w:val="{col}"/><w:sz w:val="{sz}"/><w:szCs w:val="{sz}"/></w:rPr>'
                f'<w:t xml:space="preserve">{escape(txt)}</w:t></w:r></w:p>'
            )

    def add_paragraph(self, text: str, bold_prefix: str = "", space_after: int = 100) -> None:
        runs = ""
        if bold_prefix:
            runs += (
                f'<w:r><w:rPr><w:b/><w:sz w:val="21"/><w:szCs w:val="21"/></w:rPr>'
                f'<w:t xml:space="preserve">{escape(bold_prefix)}</w:t></w:r>'
            )
        runs += (
            f'<w:r><w:rPr><w:sz w:val="21"/><w:szCs w:val="21"/></w:rPr>'
            f'<w:t xml:space="preserve">{escape(text)}</w:t></w:r>'
        )
        self.body_parts.append(
            f'<w:p><w:pPr><w:spacing w:before="40" w:after="{space_after}" w:line="276" w:lineRule="auto"/></w:pPr>{runs}</w:p>'
        )

    def add_bullet(self, bold_lead: str, text: str) -> None:
        runs = ""
        if bold_lead:
            runs += (
                f'<w:r><w:rPr><w:b/><w:sz w:val="21"/><w:szCs w:val="21"/></w:rPr>'
                f'<w:t xml:space="preserve">•  {escape(bold_lead)}</w:t></w:r>'
            )
            body = text
        else:
            body = f"•  {text}"
        runs += (
            f'<w:r><w:rPr><w:sz w:val="21"/><w:szCs w:val="21"/></w:rPr>'
            f'<w:t xml:space="preserve">{escape(body)}</w:t></w:r>'
        )
        self.body_parts.append(
            f'<w:p><w:pPr><w:ind w:left="360"/><w:spacing w:before="30" w:after="60" w:line="264" w:lineRule="auto"/></w:pPr>{runs}</w:p>'
        )

    def add_code_block(self, code_text: str) -> None:
        paras = []
        for line in code_text.rstrip("\n").splitlines():
            safe = escape(line if line else " ")
            paras.append(
                f'<w:p><w:pPr><w:shd w:val="clear" w:color="auto" w:fill="F1F5F9"/>'
                f'<w:spacing w:before="0" w:after="0" w:line="220" w:lineRule="auto"/>'
                f'<w:ind w:left="140" w:right="140"/></w:pPr>'
                f'<w:r><w:rPr><w:rFonts w:ascii="Courier New" w:hAnsi="Courier New" w:cs="Courier New"/>'
                f'<w:sz w:val="16"/><w:szCs w:val="16"/><w:color w:val="0F172A"/></w:rPr>'
                f'<w:t xml:space="preserve">{safe}</w:t></w:r></w:p>'
            )
        self.body_parts.extend(paras)

    def add_table(self, headers: list[str], rows: list[list[str]], col_widths: list[int] | None = None) -> None:
        num_cols = len(headers)
        total_w = 9360
        if col_widths is None:
            col_widths = [total_w // num_cols] * num_cols

        grid_cols = "".join(f'<w:gridCol w:w="{w}"/>' for w in col_widths)
        tbl_pr = (
            '<w:tblPr>'
            f'<w:tblW w:w="{sum(col_widths)}" w:type="dxa"/>'
            '<w:tblBorders>'
            '<w:top w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>'
            '<w:left w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>'
            '<w:bottom w:val="single" w:sz="6" w:space="0" w:color="94A3B8"/>'
            '<w:right w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>'
            '<w:insideH w:val="single" w:sz="4" w:space="0" w:color="E2E8F0"/>'
            '<w:insideV w:val="single" w:sz="4" w:space="0" w:color="E2E8F0"/>'
            '</w:tblBorders>'
            '<w:tblCellMar>'
            '<w:top w:w="70" w:type="dxa"/><w:left w:w="100" w:type="dxa"/>'
            '<w:bottom w:w="70" w:type="dxa"/><w:right w:w="100" w:type="dxa"/>'
            '</w:tblCellMar>'
            '</w:tblPr>'
        )

        def make_row(cells: list[str], is_header: bool, shade: str = "") -> str:
            tcs = []
            for idx, val in enumerate(cells):
                shd_xml = f'<w:shd w:val="clear" w:color="auto" w:fill="{shade}"/>' if shade else ""
                b_xml = "<w:b/>" if is_header else ""
                col_xml = '<w:color w:val="FFFFFF"/>' if is_header else '<w:color w:val="16202A"/>'
                tcs.append(
                    f'<w:tc><w:tcPr><w:tcW w:w="{col_widths[idx]}" w:type="dxa"/>{shd_xml}</w:tcPr>'
                    f'<w:p><w:pPr><w:spacing w:before="20" w:after="20"/></w:pPr>'
                    f'<w:r><w:rPr>{b_xml}{col_xml}<w:sz w:val="19"/><w:szCs w:val="19"/></w:rPr>'
                    f'<w:t xml:space="preserve">{escape(str(val))}</w:t></w:r></w:p></w:tc>'
                )
            hdr_prop = "<w:tblHeader/>" if is_header else ""
            return f"<w:tr><w:trPr>{hdr_prop}<w:cantSplit/></w:trPr>{''.join(tcs)}</w:tr>"

        row_xml = [make_row(headers, True, "1D4E4E")]
        for r_idx, r in enumerate(rows):
            row_xml.append(make_row(r, False, "F8FAFC" if r_idx % 2 == 1 else ""))

        self.body_parts.append(
            f'<w:tbl>{tbl_pr}<w:tblGrid>{grid_cols}</w:tblGrid>{"".join(row_xml)}</w:tbl>'
            '<w:p><w:pPr><w:spacing w:before="0" w:after="80"/></w:pPr></w:p>'
        )

    def add_image(self, filename: str, caption: str, max_width_in: float = 6.2) -> None:
        disk_path = os.path.join(FIG_DIR, filename)
        with Image.open(disk_path) as im:
            px_w, px_h = im.size
        max_emu = int(max_width_in * 914400)
        cx = px_w * EMU_PER_PX
        cy = px_h * EMU_PER_PX
        if cx > max_emu:
            scale = max_emu / cx
            cx = int(cx * scale)
            cy = int(cy * scale)

        self._img_counter += 1
        rid = f"rIdImg{self._img_counter}"
        arc_name = f"media/image{self._img_counter}.png"
        self.images.append((rid, arc_name, disk_path))

        doc_id = self._img_counter
        drawing = (
            f'<w:p><w:pPr><w:jc w:val="center"/><w:spacing w:before="100" w:after="40"/><w:keepNext/></w:pPr>'
            f'<w:r><w:drawing>'
            f'<wp:inline distT="0" distB="0" distL="0" distR="0">'
            f'<wp:extent cx="{cx}" cy="{cy}"/>'
            f'<wp:effectExtent l="0" t="0" r="0" b="0"/>'
            f'<wp:docPr id="{doc_id}" name="Picture {doc_id}"/>'
            f'<wp:cNvGraphicFramePr><a:graphicFrameLocks xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" noChangeAspect="1"/></wp:cNvGraphicFramePr>'
            f'<a:graphic xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main">'
            f'<a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture">'
            f'<pic:pic xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture">'
            f'<pic:nvPicPr><pic:cNvPr id="{doc_id}" name="{escape(filename)}"/><pic:cNvPicPr/></pic:nvPicPr>'
            f'<pic:blipFill><a:blip r:embed="{rid}"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill>'
            f'<pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm>'
            f'<a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr>'
            f'</pic:pic></a:graphicData></a:graphic></wp:inline></w:drawing></w:r></w:p>'
        )
        cap_xml = (
            f'<w:p><w:pPr><w:jc w:val="center"/><w:spacing w:before="20" w:after="140"/></w:pPr>'
            f'<w:r><w:rPr><w:i/><w:color w:val="475569"/><w:sz w:val="18"/><w:szCs w:val="18"/></w:rPr>'
            f'<w:t xml:space="preserve">{escape(caption)}</w:t></w:r></w:p>'
        )
        self.body_parts.append(drawing + cap_xml)

    def add_page_break(self) -> None:
        self.body_parts.append('<w:p><w:r><w:br w:type="page"/></w:r></w:p>')

    def save(self, out_path: str) -> None:
        content_types = (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
            '<Default Extension="rels" ContentType="application/vnd.openxmlformats-officedocument.relationships+xml"/>'
            '<Default Extension="xml" ContentType="application/xml"/>'
            '<Default Extension="png" ContentType="image/png"/>'
            '<Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>'
            '<Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/>'
            '</Types>'
        )

        root_rels = (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>'
            '</Relationships>'
        )

        img_rels = "".join(
            f'<Relationship Id="{rid}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="{arc}"/>'
            for rid, arc, _ in self.images
        )
        doc_rels = (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            '<Relationship Id="rIdStyles" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>'
            f'{img_rels}'
            '</Relationships>'
        )

        styles_xml = (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<w:styles xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
            '<w:docDefaults><w:rPrDefault><w:rPr>'
            '<w:rFonts w:ascii="Calibri" w:hAnsi="Calibri" w:cs="Calibri"/>'
            '<w:sz w:val="21"/><w:szCs w:val="21"/>'
            '</w:rPr></w:rPrDefault></w:docDefaults>'
            '<w:style w:type="paragraph" w:default="1" w:styleId="Normal"><w:name w:val="Normal"/></w:style>'
            '</w:styles>'
        )

        sect_pr = (
            '<w:sectPr>'
            '<w:pgSz w:w="11906" w:h="16838"/>'
            '<w:pgMar w:top="1080" w:right="1080" w:bottom="1080" w:left="1080" w:header="720" w:footer="720"/>'
            '</w:sectPr>'
        )

        document_xml = (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" '
            'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
            'xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing">'
            f'<w:body>{"".join(self.body_parts)}{sect_pr}</w:body>'
            '</w:document>'
        )

        with zipfile.ZipFile(out_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
            zf.writestr("[Content_Types].xml", content_types)
            zf.writestr("_rels/.rels", root_rels)
            zf.writestr("word/_rels/document.xml.rels", doc_rels)
            zf.writestr("word/styles.xml", styles_xml)
            zf.writestr("word/document.xml", document_xml)
            for _, arc, disk_path in self.images:
                zf.write(disk_path, f"word/{arc}")


def build_report() -> None:
    doc = DocxBuilder()

    doc.add_title_block()
    doc.add_table(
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
        col_widths=[2800, 6560],
    )

    doc.add_heading("Contents", level=1)
    for item in [
        "1. Executive Summary & Lab Objectives",
        "2. System Architecture & Allowed Library Compliance",
        "3. Database Design (4-Table SQLite Schema)",
        "4. Authentication, RBAC & Protected Notes REST API",
        "5. Real-Time Socket.IO Chat & Node.js EventEmitter Workflow",
        "6. Automated Testing & Rubric Mapping (2.5 Marks)",
        "7. Viva Preparation (Q&A) & Originality Declaration",
        "Appendix A: Database Schema (src/config/schema.sql)",
        "Appendix B: JWT & RBAC Middleware (src/middleware/authMiddleware.js)",
        "Appendix C: EventEmitter Bus (src/events/appEvents.js)",
    ]:
        doc.add_paragraph(item, space_after=40)

    doc.add_page_break()

    doc.add_heading("1. Executive Summary & Lab Objectives", level=1)
    doc.add_paragraph(
        "Lab 4 challenges students to build a secure, real-time server-side communication and notes platform from scratch "
        "without relying on pre-built authentication boilerplates or chat frameworks. SecureConnect implements stateless JWT "
        "authentication, bcrypt password hashing, Role-Based Access Control (RBAC), a protected Notes CRUD API, Socket.IO "
        "room chat, and a Node.js EventEmitter domain bus using only the allowed Lab 4 libraries."
    )
    doc.add_bullet("Password Security (bcrypt): ", "Hashes passwords with 10 salt rounds and never exposes password_hash in JSON responses.")
    doc.add_bullet("Stateless JWT Sessions (Cookie + Bearer): ", "Accepts tokens via httpOnly cookies or Authorization Bearer headers; returns 403 No token provided when absent.")
    doc.add_bullet("Role-Based Access Control (RBAC): ", "Enforces user, moderator, and admin permissions on /api/protected/* and /api/notes/admin/all.")
    doc.add_bullet("Real-Time Socket.IO & EventEmitter: ", "Authenticates WebSocket handshakes with JWT, persists room messages, and logs domain events automatically.")

    doc.add_heading("2. System Architecture & Allowed Library Compliance", level=1)
    doc.add_paragraph(
        "The application runs HTTP and Socket.IO together on port 5000 from server.js, backed by modular controllers, "
        "models, middleware, routes, events, and a zero-dependency vanilla HTML/CSS/JS test client in public/."
    )
    doc.add_image("fig_architecture.png", "Figure 1: SecureConnect Full-Stack Architecture, JWT/RBAC Layer & EventEmitter Bus.")
    doc.add_image("screen_auth.png", "Figure 2: Sign-In & Registration view with Quick Demo Accounts for Admin and Users.", max_width_in=5.8)

    doc.add_heading("3. Database Design (4-Table SQLite Schema)", level=1)
    doc.add_paragraph(
        "Data persistence uses Node.js v24's built-in node:sqlite (DatabaseSync) with PRAGMA foreign_keys = ON and WAL journaling. "
        "Primary keys use 24-character hex identifiers matching MongoDB ObjectId conventions."
    )
    doc.add_image("fig_er_schema.png", "Figure 3: Relational ER Diagram across users, notes, chat_messages, and event_logs.")
    doc.add_table(
        ["Table", "Core Columns", "Key Constraints & Integrity Rules"],
        [
            ["users", "id, username, email, password_hash, role, is_active, created_at", "username & email UNIQUE; role IN (user, moderator, admin)"],
            ["notes", "id, title, content, owner_id, created_at, updated_at", "FK owner_id -> users(id) ON DELETE CASCADE; indexed by owner"],
            ["chat_messages", "id, room, sender_id, sender_username, sender_role, message", "FK sender_id -> users(id) ON DELETE CASCADE; indexed by room"],
            ["event_logs", "id, event_name, actor_id, actor_username, entity_id, details_json", "AUTOINCREMENT PK; FK actor_id -> users(id) ON DELETE SET NULL"],
        ],
        col_widths=[1800, 4160, 3400],
    )

    doc.add_heading("4. Authentication, RBAC & Protected Notes REST API", level=1)
    doc.add_table(
        ["Method & Endpoint", "Access Control", "Purpose & Validation Rules"],
        [
            ["POST /api/auth/signup", "Public", "Hashes password with bcrypt; blocks admin self-signup (403); returns 201 { message, id, username, email }."],
            ["POST /api/auth/login", "Public", "Verifies bcrypt hash; sets httpOnly token cookie and returns signed JWT + user profile."],
            ["POST /api/auth/logout & GET /me", "Public / Auth", "Clears token cookie; returns authenticated req.user payload."],
            ["GET / POST /api/notes", "Authenticated", "Lists or creates owner-scoped notes (403 No token provided when unauthenticated)."],
            ["GET / PUT / DELETE /api/notes/:id", "Owner / Admin", "Reads, updates, or deletes a specific note; returns 403 for non-owners, 404 if missing."],
            ["GET /api/notes/admin/all", "Admin only", "Lists all notes across all users with owner metadata (RBAC verification)."],
            ["GET /api/protected/profile", "Authenticated", "Returns user profile and personal note count."],
            ["GET /api/protected/events", "Mod, Admin", "Returns persisted Node.js EventEmitter audit logs."],
            ["GET /api/protected/admin & PATCH .../role", "Admin only", "System metrics, user roster, and role promotion/demotion."],
        ],
        col_widths=[3000, 1600, 4760],
    )

    doc.add_heading("5. Real-Time Socket.IO Chat & Node.js EventEmitter Workflow", level=1)
    doc.add_image("fig_workflow.png", "Figure 4: End-to-End Authentication, Notes CRUD, Socket.IO & EventEmitter Pipeline.")
    doc.add_image("screen_workspace.png", "Figure 5: Live Workspace showing Notes CRUD, Socket.IO #general chat, RBAC panel & EventEmitter feed.", max_width_in=5.8)

    doc.add_heading("6. Automated Testing & Rubric Mapping (2.5 Marks)", level=1)
    doc.add_paragraph(
        "All REST endpoints, bcrypt hashes, JWT Cookie/Bearer extraction, RBAC checks, Notes ownership isolation, Socket.IO "
        "WebSocket handshakes, and EventEmitter persistence were verified using Node.js's built-in test runner (tests/api.test.js)."
    )
    doc.add_image("screen_tests.png", "Figure 6: Terminal output confirming 6/6 automated integration tests passing in <1s.")
    doc.add_table(
        ["Rubric Criterion", "Marks", "Implemented & Verified Evidence"],
        [
            ["Functionality", "1.5", "bcrypt signup/login, JWT cookie & Bearer auth, RBAC, Notes CRUD, Socket.IO room chat, EventEmitter"],
            ["API Design", "0.5", "Clean REST routes (/api/auth, /api/notes, /api/protected), accurate 201/401/403/404/409 responses"],
            ["Clean Code", "0.5", "Modular MVC + events/sockets structure, zero unauthorized libraries, 6/6 automated tests"],
            ["Total", "2.5", "All Lab 4 requirements verified end-to-end"],
        ],
        col_widths=[2600, 1100, 5660],
    )

    doc.add_heading("7. Viva Preparation (Q&A) & Originality Declaration", level=1)
    doc.add_table(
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
        col_widths=[3400, 5960],
    )

    doc.add_heading("Originality Declaration", level=2)
    doc.add_paragraph(
        "I declare that this Web Dev III Lab 4 project (SecureConnect) and report were built, tested, and verified for academic "
        "submission under Prof. Pratik Raj Verma, and I can explain the database schema, JWT/RBAC middleware, Notes API, "
        "Socket.IO handlers, and EventEmitter bus submitted."
    )
    doc.add_paragraph("Student Name: Vansh Negi     |     Roll Number: 2501730158     |     Signature: ______________________")

    appendices = [
        ("Appendix A: Database Schema — src/config/schema.sql", "src/config/schema.sql"),
        ("Appendix B: Auth & RBAC Middleware — src/middleware/authMiddleware.js", "src/middleware/authMiddleware.js"),
        ("Appendix C: EventEmitter Bus — src/events/appEvents.js", "src/events/appEvents.js"),
    ]
    for title, rel_path in appendices:
        doc.add_page_break()
        doc.add_heading(title, level=1)
        with open(os.path.join(BASE_DIR, rel_path), encoding="utf-8") as f:
            doc.add_code_block(f.read())

    doc.save(DOCX_PATH)
    print(f"Created DOCX report: {DOCX_PATH}")


if __name__ == "__main__":
    build_report()
