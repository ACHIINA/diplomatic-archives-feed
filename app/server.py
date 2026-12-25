"""Lightweight zero-dependency HTTP server for local preview & API."""
from __future__ import annotations

import json
import mimetypes
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from .db import DEFAULT_DB_PATH, closing_conn, get_record_detail, init_db, query_records
from .runner import sync_sources

STATIC_DIR = Path(__file__).resolve().parent.parent / "static"


class AppHandler(BaseHTTPRequestHandler):
    db_path: Path = DEFAULT_DB_PATH

    def log_message(self, format: str, *args) -> None:  # quiet stdout
        pass

    def _send_json(self, payload: object, status: int = 200) -> None:
        data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "strict-origin-when-cross-origin")
        self.end_headers()
        self.wfile.write(data)

    def _send_file(self, path: Path) -> None:
        if not path.is_file():
            self.send_error(404, "Not Found")
            return
        ctype, _ = mimetypes.guess_type(str(path))
        if ctype is None:
            ctype = "application/octet-stream"
        if ctype.startswith("text/") or ctype == "application/javascript":
            ctype += "; charset=utf-8"
        data = path.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("Referrer-Policy", "strict-origin-when-cross-origin")
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        path = parsed.path
        qs = parse_qs(parsed.query)

        if path == "/api/records":
            with closing_conn(self.db_path) as conn:
                items = query_records(
                    conn,
                    country=(qs.get("country") or [None])[0],
                    source_id=(qs.get("source_id") or [None])[0],
                    release_kind=(qs.get("release_kind") or [None])[0],
                    q=(qs.get("q") or [None])[0],
                    limit=min(int((qs.get("limit") or ["150"])[0]), 500),
                )
            return self._send_json({"records": items, "count": len(items)})

        if path.startswith("/api/records/"):
            raw_id = path.split("/api/records/", 1)[1].strip("/")
            if not raw_id.isdigit():
                return self._send_json({"error": "invalid id"}, status=400)
            with closing_conn(self.db_path) as conn:
                detail = get_record_detail(conn, int(raw_id))
            if detail is None:
                return self._send_json({"error": "not found"}, status=404)
            return self._send_json(detail)

        if path == "/api/sources":
            with closing_conn(self.db_path) as conn:
                rows = conn.execute(
                    """
                    SELECT s.*,
                           (SELECT COUNT(*) FROM records r WHERE r.source_id = s.id) AS record_count
                    FROM sources s
                    ORDER BY s.priority ASC, s.country ASC, s.id ASC
                    """
                ).fetchall()
                checks = conn.execute(
                    """
                    SELECT c.*, s.name_ja
                    FROM checks c
                    JOIN sources s ON s.id = c.source_id
                    ORDER BY c.id DESC
                    LIMIT 25
                    """
                ).fetchall()
            return self._send_json({
                "sources": [dict(r) for r in rows],
                "checks": [dict(c) for c in checks],
            })

        if path == "/api/summary":
            with closing_conn(self.db_path) as conn:
                total = conn.execute("SELECT COUNT(*) FROM records").fetchone()[0]
                by_country = dict(
                    conn.execute(
                        "SELECT source_country, COUNT(*) FROM records GROUP BY source_country"
                    ).fetchall()
                )
                error_sources = conn.execute(
                    "SELECT COUNT(*) FROM sources WHERE last_status = 'error'"
                ).fetchone()[0]
                ok_sources = conn.execute(
                    "SELECT COUNT(*) FROM sources WHERE last_status = 'ok'"
                ).fetchone()[0]
            return self._send_json({
                "total_records": total,
                "by_country": by_country,
                "ok_sources": ok_sources,
                "error_sources": error_sources,
            })

        if path == "/" or path == "/index.html":
            return self._send_file(STATIC_DIR / "index.html")
        candidate = (STATIC_DIR / path.lstrip("/")).resolve()
        if candidate.is_relative_to(STATIC_DIR.resolve()) and candidate.is_file():
            return self._send_file(candidate)
        self.send_error(404, "Not Found")

    def do_POST(self) -> None:
        parsed = urlparse(self.path)
        if parsed.path == "/api/sync":
            results = sync_sources(self.db_path, baseline=False)
            return self._send_json({"results": results})
        if parsed.path.startswith("/api/records/") and parsed.path.endswith("/review"):
            parts = parsed.path.strip("/").split("/")
            if len(parts) != 4 or not parts[2].isdigit():
                return self._send_json({"error": "invalid path"}, status=400)
            length = int(self.headers.get("Content-Length", "0"))
            body = json.loads(self.rfile.read(length).decode("utf-8") or "{}")
            status = body.get("review_status")
            if status not in ("pending", "approved", "needs_check"):
                return self._send_json({"error": "invalid review_status"}, status=400)
            with closing_conn(self.db_path) as conn:
                conn.execute(
                    "UPDATE records SET review_status = ? WHERE id = ?",
                    (status, int(parts[2])),
                )
                conn.commit()
            return self._send_json({"ok": True, "review_status": status})
        self.send_error(404, "Not Found")


def serve(host: str = "127.0.0.1", port: int = 8795, db_path: Path = DEFAULT_DB_PATH) -> None:
    init_db(db_path)
    AppHandler.db_path = db_path
    server = ThreadingHTTPServer((host, port), AppHandler)
    print(f"Diplomatic Archives Feed MVP listening on http://{host}:{port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8795
    serve(port=port)
