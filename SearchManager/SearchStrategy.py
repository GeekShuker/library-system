import pandas as pd
from abc import ABC, abstractmethod
from typing import Optional
from Inventory.Book import Genre


def exact_match(series: pd.Series, query: str) -> pd.Series:
    """
    Performs an exact case-insensitive match.

    Args:
        series (pd.Series): The series to search.
        query (str): The query string.

    Returns:
        pd.Series: A boolean series indicating matches.
    """
    return series.apply(lambda x: str(x).lower() == query.lower() if isinstance(x, str) else False)

def partial_match(series: pd.Series, query: str) -> pd.Series:
    query_tokens = query.lower().split()

    return series.apply(
        lambda x: any(token in str(x).lower() for token in query_tokens) if isinstance(x, str) else False
    )


class SearchStrategy(ABC):
    """Abstract base class for search strategies."""

    @abstractmethod
    def search(self, books: pd.DataFrame, query: str) -> pd.DataFrame:
        pass

    def _search_by_column(self, books: pd.DataFrame, column: str, query: str) -> pd.DataFrame:
        """Combines exact and partial matches on a single column, dropping duplicates."""
        exact_results = books[exact_match(books[column], query)]
        partial_results = books[partial_match(books[column], query)]
        return pd.concat([exact_results, partial_results]).drop_duplicates(
            subset=["title", "author", "genre", "year"]
        )


class BookSearchContext:
    """
    Context for executing search strategies.
    """

    def __init__(self, strategy: Optional[SearchStrategy] = None):
        self.strategy = strategy

    def set_strategy(self, strategy: SearchStrategy):
        """
        Sets the search strategy.

        Args:
            strategy (SearchStrategy): The search strategy.
        """
        self.strategy = strategy

    def search(self, books: pd.DataFrame, query: str) -> pd.DataFrame:
        """
        Executes the search strategy with pagination.

        Args:
            books (pd.DataFrame): The DataFrame of books.
            query (str): The search query.
        Returns:
            pd.DataFrame: A paginated DataFrame of search results.
        """
        if not self.strategy:
            raise ValueError("No search strategy set.")

        results = self.strategy.search(books, query)
        return results


class TitleSearchStrategy(SearchStrategy):
    def search(self, books: pd.DataFrame, query: str) -> pd.DataFrame:
        try:
            return self._search_by_column(books, "title", query)
        except Exception as e:
            print(f"Error during search: {e}")
            raise


class AuthorSearchStrategy(SearchStrategy):
    def search(self, books: pd.DataFrame, query: str) -> pd.DataFrame:
        try:
            return self._search_by_column(books, "author", query)
        except Exception as e:
            print(f"Error during search: {e}")
            raise

class GenreSearchStrategy(SearchStrategy):
    def search(self, books: pd.DataFrame, query: str) -> pd.DataFrame:
        try:
            genre_enum = Genre[query.replace(" ", "_").upper()]
            return books[books["genre"] == genre_enum.value]
        except KeyError:
            return books[partial_match(books["genre"], query)]


class YearSearchStrategy(SearchStrategy):
    def search(self, books: pd.DataFrame, query: str) -> pd.DataFrame:
        try:
            year_requested = int(query)
            exact_results = books[books["year"] == year_requested]
        except ValueError:
            exact_results = books.iloc[0:0]  # Return an empty DataFrame for invalid year

        # Perform partial match only on the "year" column
        partial_results = books[books["year"].astype(str).str.contains(str(query), na=False)]
        combined_results = pd.concat([exact_results, partial_results]).drop_duplicates(subset=["title", "author", "genre", "year"])
        return combined_results



class CopiesSearchStrategy(SearchStrategy):
    def search(self, books: pd.DataFrame, query: str) -> pd.DataFrame:
        try:
            year_requested = int(query)
            exact_results = books[books["copies"] == year_requested]
        except ValueError:
            exact_results = books.iloc[0:0]  # Return an empty DataFrame for invalid year

        # Perform partial match only on the "year" column
        partial_results = books[books["copies"].astype(str).str.contains(str(query), na=False)]
        combined_results = pd.concat([exact_results, partial_results]).drop_duplicates(
            subset=["title", "author", "genre", "year"])
        return combined_results
