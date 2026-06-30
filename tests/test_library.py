import tempfile
import unittest
from pathlib import Path

from app import library


class LibraryTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db = Path(self.tmp.name) / "library.db"
        library.init_db(self.db)

    def tearDown(self):
        self.tmp.cleanup()

    def test_seeded_books_are_searchable(self):
        books = library.list_books(self.db, "devops")
        self.assertGreaterEqual(len(books), 2)
        self.assertTrue(all("available_copies" in book for book in books))

    def test_loan_and_return_flow(self):
        book = library.list_books(self.db)[0]
        loan = library.create_loan({"book_id": book["id"], "borrower": "Amina Test"}, self.db)
        self.assertIsNone(loan["returned_at"])
        active = library.list_loans(self.db, active_only=True)
        self.assertEqual(len(active), 1)
        returned = library.return_loan(loan["id"], self.db)
        self.assertIsNotNone(returned["returned_at"])

    def test_duplicate_author_is_rejected(self):
        library.create_author({"name": "Unique Author"}, self.db)
        with self.assertRaises(library.LibraryError):
            library.create_author({"name": "Unique Author"}, self.db)


if __name__ == "__main__":
    unittest.main()

