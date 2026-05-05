import pytest
import pandas as pd
from unittest.mock import MagicMock

from Inventory.Book import Book, Genre
from SearchManager.SearchStrategy import TitleSearchStrategy
from exceptions import (
    BookNotFoundError,
    ClientNotFoundError,
    ClientAlreadyInClientListError,
)
from UserManager.Librarian import Librarian


class MockClient:
    """Minimal client stub — no file I/O."""
    def __init__(self, name, phone):
        self.name = name
        self.phone = phone
        self.loaned_books = []
        self.waiting_list = []

    def __str__(self):
        return f"{self.name},{self.phone}"

    def update(self, subject, message):
        pass


def _make_librarian():
    lib = Librarian.__new__(Librarian)
    lib.observers = []
    lib.logger = MagicMock()
    lib.inventory = MagicMock()
    return lib


def _make_book(copies=1, loaned_count=0, client_list=None, waiting_list=None):
    return Book(
        "Test Book", "Author", copies, loaned_count >= copies, loaned_count,
        Genre.FICTION, 2020, 0,
        client_list=client_list if client_list is not None else [],
        waiting_list=waiting_list if waiting_list is not None else [],
    )


class TestErrorPaths:

    def test_loan_book_not_found_returns_false(self):
        lib = _make_librarian()
        lib.inventory.find_book.return_value = None
        result = lib.loan_book_to_client(_make_book(), MockClient("Alice", "111"))
        assert result is False

    def test_loan_book_no_copies_available_returns_false(self):
        lib = _make_librarian()
        book = _make_book(copies=1, loaned_count=1)
        lib.inventory.find_book.return_value = book
        result = lib.loan_book_to_client(book, MockClient("Bob", "222"))
        assert result is False

    def test_return_book_client_never_borrowed_raises(self):
        lib = _make_librarian()
        book = _make_book(client_list=[])
        lib.inventory.find_book.return_value = book
        with pytest.raises(ClientNotFoundError):
            lib.return_book_from_client(book, MockClient("Carol", "333"))

    def test_add_to_waiting_list_client_already_registered_raises(self):
        lib = _make_librarian()
        client = MockClient("Dan", "444")
        book = _make_book(client_list=[str(client)])
        lib.inventory.find_book.return_value = book
        with pytest.raises(ClientAlreadyInClientListError):
            lib.add_to_waiting_list(book, client)

    def test_search_by_missing_column_raises_key_error(self):
        df = pd.DataFrame([{"author": "Someone", "year": 2000}])
        with pytest.raises(KeyError):
            TitleSearchStrategy().search(df, "anything")

    def test_remove_book_not_found_returns_false(self):
        lib = _make_librarian()
        lib.inventory.find_book.return_value = None
        result = lib.remove_book(_make_book())
        assert result is False
