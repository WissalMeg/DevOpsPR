from __future__ import annotations

import json
import os
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from app import library


ROOT = Path(__file__).resolve().parent
STATIC_DIR = ROOT / "static"
DB_PATH = Path(os.environ.get("DATABASE_URL", library.DEFAULT_DB))


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(STATIC_DIR), **kwargs)

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        query = parse_qs(parsed.query)
        if parsed.path == "/api/health":
            self.send_json({"status": "ok", "service": "bibliotheque-devops"})
        elif parsed.path == "/api/books":
            self.send_json(library.list_books(DB_PATH, query.get("q", [""])[0]))
        elif parsed.path == "/api/authors":
            self.send_json(library.list_authors(DB_PATH))
        elif parsed.path == "/api/loans":
            self.send_json(library.list_loans(DB_PATH, query.get("active", ["false"])[0] == "true"))
        else:
            if parsed.path == "/":
                self.path = "/index.html"
            super().do_GET()

    def do_POST(self) -> None:
        parsed = urlparse(self.path)
        try:
            payload = self.read_json()
            if parsed.path == "/api/authors":
                self.send_json(library.create_author(payload, DB_PATH), 201)
            elif parsed.path == "/api/books":
                self.send_json(library.create_book(payload, DB_PATH), 201)
            elif parsed.path == "/api/loans":
                self.send_json(library.create_loan(payload, DB_PATH), 201)
            elif parsed.path.startswith("/api/loans/") and parsed.path.endswith("/return"):
                loan_id = int(parsed.path.split("/")[3])
                self.send_json(library.return_loan(loan_id, DB_PATH))
            else:
                self.send_json({"error": "Not found"}, 404)
        except library.LibraryError as exc:
            self.send_json({"error": str(exc)}, exc.status)
        except (ValueError, json.JSONDecodeError):
            self.send_json({"error": "Invalid request body"}, 400)

    def read_json(self) -> dict:
        length = int(self.headers.get("Content-Length", 0))
        if length == 0:
            return {}
        return json.loads(self.rfile.read(length).decode("utf-8"))

    def send_json(self, body, status: int = 200) -> None:
        payload = json.dumps(body, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)


def main() -> None:
    library.init_db(DB_PATH)
    port = int(os.environ.get("PORT", "8000"))
    server = ThreadingHTTPServer(("0.0.0.0", port), Handler)
    print(f"Bibliotheque DevOps running on http://0.0.0.0:{port}")
    server.serve_forever()


if __name__ == "__main__":
    main()

