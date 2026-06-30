from __future__ import annotations

import sqlite3
from contextlib import closing
from datetime import date
from pathlib import Path
from typing import Any


DEFAULT_DB = Path("data/library.db")


class LibraryError(Exception):
    def __init__(self, message: str, status: int = 400) -> None:
        super().__init__(message)
        self.status = status


def connect(db_path: str | Path = DEFAULT_DB) -> sqlite3.Connection:
    path = Path(db_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db(db_path: str | Path = DEFAULT_DB, seed: bool = True) -> None:
    with closing(connect(db_path)) as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS authors (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE,
                bio TEXT NOT NULL DEFAULT ''
            );

            CREATE TABLE IF NOT EXISTS books (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                category TEXT NOT NULL,
                isbn TEXT NOT NULL UNIQUE,
                total_copies INTEGER NOT NULL CHECK(total_copies > 0),
                author_id INTEGER NOT NULL REFERENCES authors(id) ON DELETE RESTRICT
            );

            CREATE TABLE IF NOT EXISTS loans (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                book_id INTEGER NOT NULL REFERENCES books(id) ON DELETE RESTRICT,
                borrower TEXT NOT NULL,
                borrowed_at TEXT NOT NULL,
                returned_at TEXT,
                CHECK(returned_at IS NULL OR returned_at >= borrowed_at)
            );
            """
        )
        if seed and conn.execute("SELECT COUNT(*) FROM books").fetchone()[0] == 0:
            _seed(conn)
        conn.commit()


def _seed(conn: sqlite3.Connection) -> None:
    authors = [
        ("Robert C. Martin", "Auteur de reference sur le clean code."),
        ("Gene Kim", "Specialiste DevOps et organisation IT."),
        ("Nicole Forsgren", "Chercheuse sur la performance logicielle."),
    ]
    conn.executemany("INSERT INTO authors(name, bio) VALUES (?, ?)", authors)
    author_ids = {row["name"]: row["id"] for row in conn.execute("SELECT id, name FROM authors")}
    books = [
        ("Clean Code", "Software Engineering", "9780132350884", 4, author_ids["Robert C. Martin"]),
        ("The Phoenix Project", "DevOps", "9780988262591", 3, author_ids["Gene Kim"]),
        ("Accelerate", "DevOps", "9781942788331", 2, author_ids["Nicole Forsgren"]),
    ]
    conn.executemany(
        "INSERT INTO books(title, category, isbn, total_copies, author_id) VALUES (?, ?, ?, ?, ?)",
        books,
    )


def row_to_dict(row: sqlite3.Row) -> dict[str, Any]:
    return {key: row[key] for key in row.keys()}


def list_books(db_path: str | Path = DEFAULT_DB, search: str = "") -> list[dict[str, Any]]:
    query = """
        SELECT b.id, b.title, b.category, b.isbn, b.total_copies,
               a.id AS author_id, a.name AS author_name,
               b.total_copies - COUNT(CASE WHEN l.returned_at IS NULL THEN 1 END) AS available_copies
        FROM books b
        JOIN authors a ON a.id = b.author_id
        LEFT JOIN loans l ON l.book_id = b.id
        WHERE (? = '' OR LOWER(b.title) LIKE ? OR LOWER(a.name) LIKE ? OR LOWER(b.category) LIKE ?)
        GROUP BY b.id
        ORDER BY b.title
    """
    term = f"%{search.lower()}%"
    with closing(connect(db_path)) as conn:
        return [row_to_dict(row) for row in conn.execute(query, (search, term, term, term))]


def list_authors(db_path: str | Path = DEFAULT_DB) -> list[dict[str, Any]]:
    with closing(connect(db_path)) as conn:
        return [row_to_dict(row) for row in conn.execute("SELECT * FROM authors ORDER BY name")]


def create_author(payload: dict[str, Any], db_path: str | Path = DEFAULT_DB) -> dict[str, Any]:
    name = str(payload.get("name", "")).strip()
    bio = str(payload.get("bio", "")).strip()
    if not name:
        raise LibraryError("Author name is required")
    with closing(connect(db_path)) as conn:
        try:
            cur = conn.execute("INSERT INTO authors(name, bio) VALUES (?, ?)", (name, bio))
            conn.commit()
        except sqlite3.IntegrityError as exc:
            raise LibraryError("Author already exists", 409) from exc
        return row_to_dict(conn.execute("SELECT * FROM authors WHERE id = ?", (cur.lastrowid,)).fetchone())


def create_book(payload: dict[str, Any], db_path: str | Path = DEFAULT_DB) -> dict[str, Any]:
    title = str(payload.get("title", "")).strip()
    category = str(payload.get("category", "")).strip()
    isbn = str(payload.get("isbn", "")).strip()
    author_id = int(payload.get("author_id") or 0)
    total_copies = int(payload.get("total_copies") or 0)
    if not all([title, category, isbn, author_id, total_copies > 0]):
        raise LibraryError("title, category, isbn, author_id and total_copies are required")
    with closing(connect(db_path)) as conn:
        try:
            cur = conn.execute(
                "INSERT INTO books(title, category, isbn, total_copies, author_id) VALUES (?, ?, ?, ?, ?)",
                (title, category, isbn, total_copies, author_id),
            )
            conn.commit()
        except sqlite3.IntegrityError as exc:
            raise LibraryError("Book cannot be created; verify ISBN and author", 409) from exc
    return next(book for book in list_books(db_path) if book["id"] == cur.lastrowid)


def create_loan(payload: dict[str, Any], db_path: str | Path = DEFAULT_DB) -> dict[str, Any]:
    book_id = int(payload.get("book_id") or 0)
    borrower = str(payload.get("borrower", "")).strip()
    if not book_id or not borrower:
        raise LibraryError("book_id and borrower are required")
    with closing(connect(db_path)) as conn:
        book = conn.execute(
            """
            SELECT b.total_copies,
                   b.total_copies - COUNT(CASE WHEN l.returned_at IS NULL THEN 1 END) AS available
            FROM books b LEFT JOIN loans l ON l.book_id = b.id
            WHERE b.id = ?
            GROUP BY b.id
            """,
            (book_id,),
        ).fetchone()
        if not book:
            raise LibraryError("Book not found", 404)
        if book["available"] <= 0:
            raise LibraryError("No copy available for this book", 409)
        cur = conn.execute(
            "INSERT INTO loans(book_id, borrower, borrowed_at) VALUES (?, ?, ?)",
            (book_id, borrower, date.today().isoformat()),
        )
        conn.commit()
        return get_loan(cur.lastrowid, db_path)


def get_loan(loan_id: int, db_path: str | Path = DEFAULT_DB) -> dict[str, Any]:
    with closing(connect(db_path)) as conn:
        row = conn.execute(
            """
            SELECT l.id, l.book_id, b.title AS book_title, l.borrower, l.borrowed_at, l.returned_at
            FROM loans l JOIN books b ON b.id = l.book_id
            WHERE l.id = ?
            """,
            (loan_id,),
        ).fetchone()
        if not row:
            raise LibraryError("Loan not found", 404)
        return row_to_dict(row)


def list_loans(db_path: str | Path = DEFAULT_DB, active_only: bool = False) -> list[dict[str, Any]]:
    where = "WHERE l.returned_at IS NULL" if active_only else ""
    with closing(connect(db_path)) as conn:
        return [
            row_to_dict(row)
            for row in conn.execute(
                f"""
                SELECT l.id, l.book_id, b.title AS book_title, l.borrower, l.borrowed_at, l.returned_at
                FROM loans l JOIN books b ON b.id = l.book_id
                {where}
                ORDER BY l.borrowed_at DESC, l.id DESC
                """
            )
        ]


def return_loan(loan_id: int, db_path: str | Path = DEFAULT_DB) -> dict[str, Any]:
    with closing(connect(db_path)) as conn:
        row = conn.execute("SELECT returned_at FROM loans WHERE id = ?", (loan_id,)).fetchone()
        if not row:
            raise LibraryError("Loan not found", 404)
        if row["returned_at"] is not None:
            raise LibraryError("Loan already returned", 409)
        conn.execute("UPDATE loans SET returned_at = ? WHERE id = ?", (date.today().isoformat(), loan_id))
        conn.commit()
    return get_loan(loan_id, db_path)

