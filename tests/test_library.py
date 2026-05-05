import pandas as pd
import pytest

from Inventory.Book import Book, Genre
from SearchManager.SearchStrategy import (
    TitleSearchStrategy,
    AuthorSearchStrategy,
    GenreSearchStrategy,
    YearSearchStrategy,
    BookSearchContext,
)
from exceptions import (
    BookInventoryError,
    FileNotFound,
    DataUpdateError,
    DataSaveError,
    InvalidBookData,
    BookRemovalError,
    BookNotFoundError,
    LoanError,
)


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture
def sample_book():
    return Book("1984", "George Orwell", 3, False, 0, Genre.DYSTOPIAN, 1949, popularity=5)

@pytest.fixture
def book_df():
    return pd.DataFrame([
        {"title": "1984", "author": "George Orwell", "copies": 3, "is_loaned": "No",
         "loaned_count": 0, "genre": "Dystopian", "year": 1949, "popularity": 5,
         "client_list": "", "waiting_list": ""},
        {"title": "Brave New World", "author": "Aldous Huxley", "copies": 2, "is_loaned": "No",
         "loaned_count": 0, "genre": "Dystopian", "year": 1932, "popularity": 3,
         "client_list": "", "waiting_list": ""},
        {"title": "The Great Gatsby", "author": "F. Scott Fitzgerald", "copies": 1, "is_loaned": "Yes",
         "loaned_count": 1, "genre": "Fiction", "year": 1925, "popularity": 8,
         "client_list": "", "waiting_list": ""},
    ])


# ---------------------------------------------------------------------------
# Book tests
# ---------------------------------------------------------------------------

class TestBook:
    def test_attributes(self, sample_book):
        assert sample_book.title == "1984"
        assert sample_book.author == "George Orwell"
        assert sample_book.copies == 3
        assert sample_book.genre == Genre.DYSTOPIAN
        assert sample_book.year == 1949

    def test_is_available_when_copies_exceed_loaned(self, sample_book):
        assert sample_book.is_available_b() is True

    def test_not_available_when_all_copies_loaned(self):
        book = Book("Test", "Author", 2, True, 2, Genre.FICTION, 2000, popularity=0)
        assert book.is_available_b() is False

    def test_equality(self, sample_book):
        other = Book("1984", "George Orwell", 5, True, 3, Genre.DYSTOPIAN, 1949, popularity=10)
        assert sample_book == other

    def test_inequality_different_title(self, sample_book):
        other = Book("Animal Farm", "George Orwell", 3, False, 0, Genre.DYSTOPIAN, 1949, popularity=5)
        assert sample_book != other

    def test_hash_consistency(self, sample_book):
        other = Book("1984", "George Orwell", 3, False, 0, Genre.DYSTOPIAN, 1949, popularity=5)
        assert hash(sample_book) == hash(other)

    def test_default_empty_lists(self, sample_book):
        assert sample_book.client_list == []
        assert sample_book.waiting_list == []

    def test_get_first_in_waiting_list(self):
        book = Book("Test", "Author", 1, False, 0, Genre.FICTION, 2000, popularity=0,
                    waiting_list=["Alice,555"])
        name, phone = book.get_first_in_waiting_list()
        assert name == "Alice"
        assert phone == "555"


# ---------------------------------------------------------------------------
# SearchStrategy tests (in-memory DataFrames, no file I/O)
# ---------------------------------------------------------------------------

class TestTitleSearchStrategy:
    def test_exact_match(self, book_df):
        results = TitleSearchStrategy().search(book_df, "1984")
        assert len(results) == 1
        assert results.iloc[0]["title"] == "1984"

    def test_partial_match(self, book_df):
        results = TitleSearchStrategy().search(book_df, "Great")
        assert len(results) == 1
        assert "Gatsby" in results.iloc[0]["title"]

    def test_no_match(self, book_df):
        results = TitleSearchStrategy().search(book_df, "zzznomatch")
        assert results.empty


class TestAuthorSearchStrategy:
    def test_exact_match(self, book_df):
        results = AuthorSearchStrategy().search(book_df, "George Orwell")
        assert len(results) == 1

    def test_partial_match(self, book_df):
        results = AuthorSearchStrategy().search(book_df, "Huxley")
        assert len(results) == 1
        assert results.iloc[0]["author"] == "Aldous Huxley"


class TestYearSearchStrategy:
    def test_year_match(self, book_df):
        results = YearSearchStrategy().search(book_df, "1949")
        assert len(results) == 1
        assert results.iloc[0]["year"] == 1949

    def test_invalid_year_returns_empty(self, book_df):
        results = YearSearchStrategy().search(book_df, "notayear")
        assert results.empty


class TestBookSearchContext:
    def test_raises_without_strategy(self, book_df):
        ctx = BookSearchContext()
        with pytest.raises(ValueError):
            ctx.search(book_df, "anything")

    def test_uses_set_strategy(self, book_df):
        ctx = BookSearchContext()
        ctx.set_strategy(TitleSearchStrategy())
        results = ctx.search(book_df, "1984")
        assert len(results) == 1


# ---------------------------------------------------------------------------
# Exception hierarchy tests
# ---------------------------------------------------------------------------

class TestExceptions:
    def test_file_not_found_is_inventory_error(self):
        assert issubclass(FileNotFound, BookInventoryError)

    def test_data_update_error_is_inventory_error(self):
        assert issubclass(DataUpdateError, BookInventoryError)

    def test_data_save_error_is_inventory_error(self):
        assert issubclass(DataSaveError, BookInventoryError)

    def test_invalid_book_data_is_inventory_error(self):
        assert issubclass(InvalidBookData, BookInventoryError)

    def test_book_removal_error_is_inventory_error(self):
        assert issubclass(BookRemovalError, BookInventoryError)

    def test_book_not_found_error_is_inventory_error(self):
        assert issubclass(BookNotFoundError, BookInventoryError)

    def test_loan_error_is_inventory_error(self):
        assert issubclass(LoanError, BookInventoryError)

    def test_book_not_found_message(self):
        e = BookNotFoundError("Dune")
        assert "Dune" in str(e)

    def test_book_removal_error_message(self):
        e = BookRemovalError("Dune")
        assert "Dune" in str(e)

    def test_loan_error_message(self):
        e = LoanError("Dune")
        assert "Dune" in str(e)

    def test_catch_subclass_as_base(self):
        with pytest.raises(BookInventoryError):
            raise BookNotFoundError("Dune")
