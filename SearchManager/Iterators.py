import pandas as pd

class BookIterator:
    def __init__(self, books_df: pd.DataFrame):
        self.books_df = books_df

    def iterate_by_title(self) -> pd.DataFrame:
        return self.books_df.sort_values(by="title")

    def iterate_by_author(self) -> pd.DataFrame:
        return self.books_df.sort_values(by="author")

    def iterate_by_genre(self) -> pd.DataFrame:
        return self.books_df.sort_values(by="genre")

    def iterate_by_year(self) -> pd.DataFrame:
        return self.books_df.sort_values(by="year")

    def iterate_by_copies(self) -> pd.DataFrame:
        return self.books_df.sort_values(by="copies")


    def iterate_by_popularity(self) -> pd.DataFrame:
        """
        Returns a DataFrame of books sorted by popularity in descending order.
        """
        return self.books_df.sort_values(by="popularity", ascending=False)


