
import pandas as pd

from Inventory.BookFactory import BookFactory
from Inventory.Book import Book, Genre
from Inventory import BookFactory
from SearchManager.SearchStrategy import SearchStrategy, BookSearchContext
from UserManager.Client import Client




class BookInventory:
    """
    Manages a collection of Book objects.
    Implements a Singleton pattern to ensure only one instance exists.
    - books.csv: all books in the library's inventory
    - available_books.csv: only books that have at least 1 copy available
    - loaned_books.csv: only books that have at least 1 copy loaned out
    """

    _instance = None  # This will store the singleton instance

    def __new__(cls, *args, **kwargs):
        if not cls._instance:
            cls._instance = super(BookInventory, cls).__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        if not self._initialized:
            self._initialized = True  # Ensure that __init__ does not reinitialize the singleton instance
            self.books_df = pd.DataFrame(columns=[
                "title", "author", "copies", "is_loaned", "loaned_count", "genre", "year", 'client_list', 'waiting_list', 'popularity'
            ])
            self.all_books = []
            self.loaned_books = []
            self.available_books = []
            self.load_books()
            self.search_context = BookSearchContext()


    def load_books(self,):
        """
        Loads the entire collection of books from books.csv into memory.
        """
        books_csv = "Inventory/books.csv"
        # Load books as a list of Book objects
        books = BookFactory.BookFactory.load_books_from_csv(books_csv)
        self.all_books = books
        # Convert the list of Book objects to a DataFrame
        self.books_df = pd.DataFrame([book.to_dict() for book in books])
        self._update_available_and_loaned_books()
        self.add_clients()


    def _update_available_and_loaned_books(self):
        """
        Updates the lists of available and loaned books.
        """
        self.available_books = [
            Book(
                title=row["title"],
                author=row["author"],
                copies=row["copies"],
                is_loaned=row["is_loaned"],
                loaned_count=row["loaned_count"],
                genre=Genre[row["genre"].replace(" ", "_").upper()],
                year=row["year"],
                popularity=row["popularity"],

                client_list=row["client_list"].split("|"),
                waiting_list=row["waiting_list"].split("|"),
            )
            for _, row in self.books_df[self.books_df["copies"] > self.books_df["loaned_count"]].iterrows()
        ]

        self.loaned_books = [
            Book(
                title=row["title"],
                author=row["author"],
                copies=row["copies"],
                is_loaned=row["is_loaned"],
                loaned_count=row["loaned_count"],
                genre=Genre[row["genre"].replace(" ", "_").upper()],
                year=row["year"],
                popularity=row["popularity"],

                client_list=row["client_list"].split("|"),
                waiting_list=row["waiting_list"].split("|"),
            )
            for _, row in self.books_df[self.books_df["loaned_count"] > 0].iterrows()
        ]

    def add_book(self, book: Book) -> bool:
        """
        Adds a new book to the inventory if it doesn't already exist.
        """
        try:
            books_csv = "Inventory/books.csv"
            BookFactory.BookFactory.save_book_to_csv(book,books_csv)
            self.load_books()
            return True
        except Exception as e:
            return False

    def remove_book(self, book: Book) -> bool:
        """
        Removes a book from the inventory by erasing its line from the CSV file.

        Args:
            book (Book): The book to remove.

        Returns:
            bool: True if the book was removed successfully, False otherwise.
        """
        file_path = 'Inventory/books.csv'
        try:
            # Open the file for reading and writing
            with open(file_path, 'r') as file:
                lines = file.readlines()

            # Open the file for overwriting
            with open(file_path, 'w') as file:
                found = False
                for line in lines:
                    # Split the line into fields
                    fields = line.strip().split(',')

                    # Check if the line matches the book's details (title, author, year)
                    if (fields[0].strip().lower() == book.title.lower() and
                            fields[1].strip().lower() == book.author.lower()):
                        found = True
                        continue  # Skip writing this line (removing it)

                    # Write all other lines back to the file
                    file.write(line)

            if found:
                self.load_books()
                return True
            else:
                return False
        except Exception as e:
            print(f"Error removing book: {e}")
            return False

    def update_book(self, original_book: Book, title: str, author: str, copies: int, genre: Genre, year: int) -> bool:
        """
        Updates details of an existing book in the inventory.
        """
        try:

            # Construct the condition to locate the original book in the DataFrame
            condition = (
                    (self.books_df["title"].str.lower() == original_book.title.lower()) &
                    (self.books_df["author"].str.lower() == original_book.author.lower())
            # Assuming year is also a criterion to match the exact book
            )

            # Check if the book exists in the DataFrame
            if not self.books_df[condition].empty:
                # Update the book details
                self.books_df.loc[condition, ["title", "author", "copies", "genre", "year"]] = [
                    title, author, copies, genre.value, year
                ]
                # Save the changes back to the CSV file
                self.books_df.to_csv('Inventory/books.csv', index=False)
                self.load_books()
                return True
            else:
                return False
        except Exception as e:
            print(f"Error updating book: {e}")
            return False

    def search_books(self, strategy: SearchStrategy, query: str) -> pd.DataFrame:
        self.search_context.set_strategy(strategy)
        return self.search_context.search(self.books_df, query)

    def find_book(self, book: Book) ->Book:
        condition = (
                (self.books_df["title"].str.lower() == book.title.lower()) &
                (self.books_df["author"].str.lower() == book.author.lower()) &
                (self.books_df["year"] == book.year)
        )
        match = self.books_df[condition]
        if not match.empty:
            row = match.iloc[0]
            return Book(
                title=row["title"],
                author=row["author"],
                copies=int(row["copies"]),
                is_loaned=row["is_loaned"],
                loaned_count=int(row["loaned_count"]),
                genre=Genre[row["genre"].replace(" ", "_").upper()],
                year=row["year"],
                popularity=row["popularity"],

                client_list=row["client_list"].split("|"),
                waiting_list=row["waiting_list"].split("|"),
            )
        return None

    # -------------------------------------------------------------------------
    # GETTERS / SEARCH
    # -------------------------------------------------------------------------
    def get_all_books(self):
        """
        Returns all books as a list of Book objects.
        """
        return self.all_books

    def get_all_available_books(self):
        """
        Returns all avaiable books as a list of Book objects.
        """
        return self.available_books
    def get_all_loaned_books(self):
        """
        Returns all loaned books as a list of Book objects.
        """
        return self.loaned_books



    # -------------------------------------------------------------------------
    # LOAN / RETURN
    # -------------------------------------------------------------------------
    def loan_book(self, loaned_book: Book, client: Client) -> bool:
        """
        Loan a book to a client if available. Updates the client list, loaned count, and book popularity in the inventory CSV.
        """
        file_path = "Inventory/books.csv"
        try:
            # Load the existing books file
            df = pd.read_csv(file_path)

            # Fill NaN values with empty strings for processing
            df['client_list'] = df['client_list'].fillna('')

            # Find the matching row based on the title

            matching_row = (
                    (df['title'] == loaned_book.title) &
                    (df['author'] == loaned_book.author)
            )
            # Check if the book is available for loan
            if matching_row.any():
                # Update the book's loan state
                loaned_book.is_loaned = True
                loaned_book.loaned_count += 1
                loaned_book.popularity += 1
                loaned_book.client_list.append(f"{client.name},{client.phone}")

                # Update the DataFrame
                df.loc[matching_row, 'is_loaned'] = "Yes"
                df.loc[matching_row, 'loaned_count'] += 1
                df.loc[matching_row, 'popularity'] += 1
                df.loc[matching_row, 'client_list'] = df.loc[matching_row, 'client_list'].apply(
                    lambda x: f"{x}|{client.name},{client.phone}" if x else f"{client.name},{client.phone}"
                )

                # Save the updated DataFrame back to the CSV
                df.to_csv(file_path, index=False)

                # Update the client object
                if not loaned_book.title in client.loaned_books:
                    client.loaned_books.append(loaned_book.title)

                # Reload the books to refresh the internal state
                self.load_books()

                return True
            else:
                # Log the unavailability of the book
                return False
        except Exception as e:
            return False

    def return_book(self, return_book: Book, client: Client) -> bool:
        """
        Handles returning a book by a specific client. Updates the CSV and book/client states.
        """
        file_path = "Inventory/books.csv"
        try:
            # Load the CSV file
            df = pd.read_csv(file_path)

            # Find the matching row for the book
            matching_row = (
                    (df['title'] == return_book.title) &
                    (df['author'] == return_book.author)
            )
            if not matching_row.any():
                return False

            # Update the client list by removing the client
            def remove_client(entry):
                clients = entry.split("|") if entry else []
                client_info = f"{client.name},{client.phone}"
                updated_clients = [c for c in clients if c.strip() != client_info.strip()]
                return "|".join(updated_clients)

            # Update the book and client states
            return_book.client_list.remove(f"{client.name},{client.phone}")
            client.loaned_books.remove(return_book.title)

            # Update the DataFrame
            df.loc[matching_row, 'is_loaned'] = "Yes" if len(return_book.client_list) > 0 else "No"
            df.loc[matching_row, 'loaned_count'] = df.loc[matching_row, 'loaned_count'] - 1
            df.loc[matching_row, 'client_list'] = df.loc[matching_row, 'client_list'].apply(remove_client)

            # Save the updated DataFrame back to the CSV
            df.to_csv(file_path, index=False)

            # Reload the books to refresh the internal state
            self.load_books()

            # Log success
            return True
        except Exception as e:
            return False

    def add_waiting_list_b(self,book:Book, client: Client):
        """
            Adds a client to the waiting list and updates the CSV.
        """
        # Load the file
        file_path = "Inventory/books.csv"
        df = pd.read_csv(file_path)

        # Fill NaN values with empty strings before conversion to string type
        df['waiting_list'] = df['waiting_list'].fillna('')

        # Find the matching row based on the title
        matching_row = (
                (df['title'] == book.title) &
                (df['author'] == book.author)
        )
        # Update the client_list column by appending the new client

        df.loc[matching_row, 'popularity'] = df.loc[matching_row, 'popularity'] + int(1)
        df.loc[matching_row, 'waiting_list'] = df.loc[matching_row, 'waiting_list'].apply(
            lambda x: f"{x}|{client.name},{client.phone}" if x else f"{client.name},{client.phone}"
        )

        # Save the updated DataFrame back to the CSV
        df.to_csv(file_path, index=False)

        # Update the client object
        if not book.title in client.waiting_list:
            client.waiting_list.append(book.title)

    def remove_waiting_list(self,book:Book, client: Client):
            """
            Removes a client from the waiting list and updates the CSV.
            """
            file_path = "Inventory/books.csv"
            df = pd.read_csv(file_path)

            # Ensuring matching is done correctly
            matching_row = (
                    (df['title'] == book.title) &
                    (df['author'] == book.author)
            )
            def remove_client(entry):
                # Debugging output to understand what's being compared
                clients = entry.split("|") if entry else []
                client_info = f"{client.name},{client.phone}"  # Ensure this is 'name,phone'
                updated_clients = [c for c in clients if
                                   c.strip() != client_info.strip()]  # Strip spaces for safer comparison
                return "|".join(updated_clients)

            df.loc[matching_row, 'waiting_list'] = df.loc[matching_row, 'waiting_list'].apply(remove_client)

            # Save the updated DataFrame back to the CSV
            df.to_csv(file_path, index=False)
            client.waiting_list.remove(book.title)

    def add_clients(self):
        for book in self.all_books:
            for c in book.client_list:
                a = Client.get_or_create_client(c.name, c.phone)
                if book.title not in a.loaned_books:
                    a.loaned_books.append(book.title)
            for w in book.waiting_list:
                a = Client.get_or_create_client(w.name, w.phone)
                if book.title not in a.waiting_list:
                    a.waiting_list.append(book.title)

