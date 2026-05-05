import pandas as pd

from Inventory.Book import Book
from Inventory.Book import Genre
from Inventory.BookFactory import BookFactory
from Inventory.BookInventory import BookInventory
from LogManager.Logger import Logger
from NotificationManager.Subject import Subject
from SearchManager.SearchStrategy import AuthorSearchStrategy, YearSearchStrategy, GenreSearchStrategy, \
    CopiesSearchStrategy, TitleSearchStrategy
from UserManager.Client import Client
from UserManager.User import User
from SearchManager.Iterators import BookIterator
from exceptions import BookNotFoundError, BookRemovalError, ClientNotFoundError, BookReturnError, \
    ClientAlreadyInWaitingListError, LoanError, DataUpdateError, ClientAlreadyInClientListError


class Librarian(User,Subject):

    def __init__(self, username: str, plain_password: str):
        User.__init__(self, username, plain_password)  # Explicitly initialize User
        Subject.__init__(self)  # Explicitly initialize Subject
        self.inventory = BookInventory()
        self.logger = Logger()
        self.factory = BookFactory()
        self._upload_observers()
    # -------------------------------------------------------------------------
    # book action
    # -------------------------------------------------------------------------
    @Logger.log_action("Add Book")
    def add_book(self, title: str, author: str, copies: int, genre: Genre, year: int) -> bool:
        """
       Adds a new book to the library if it doesn't already exist.
        """

        try:
            new_book = self.factory.create_book(title, author, copies, False, 0, genre, year,client_list=[],waiting_list=[],popularity=0)

            if self.inventory.add_book(new_book):
                return True
            else:
                return False
        except Exception as e:
            self.logger.write_log("Add Book", f"Error adding book '{title}': {e}", "ERROR")
            return False

    @Logger.log_action("remove_book")
    def remove_book(self, book: Book) -> bool:
        """
        Removes a book from the library inventory.

        :param book: The Book object to remove.
        :return: True if the book was removed successfully, False otherwise.
        :raises BookNotFoundError: If the book is not found in the inventory.
        :raises BookRemovalError: If the book cannot be removed due to non-empty client list.
        """
        try:
            # Check if the book exists in the inventory
            removed_book = self.inventory.find_book(book)
            if not removed_book:
                raise BookNotFoundError(book.title)

            # Prevent removal if the client list is not empty
            if str(removed_book.client_list) != str(['']):

                for client_list in removed_book.client_list:
                    for o in self.observers:
                        if str(client_list) == str(o):
                            self.notify(o,f"please return book {removed_book.title}")

                raise BookRemovalError(book.title, message="The client list for this book is not empty.")

            # Proceed to remove the book
            return self.inventory.remove_book(book)

        except BookNotFoundError as e:
            self.logger.write_log("Remove Book", str(e), "ERROR")
            return False

        except BookRemovalError as e:
            self.logger.write_log("Remove Book", str(e), "ERROR")
            return False

        except Exception as e:
            self.logger.write_log("Remove Book", f"Unexpected error: {e}", "ERROR")
            return False

    @Logger.log_action("update_book")
    def update_book(self, original_book: Book, title: str, author: str, copies: int, genre: Genre, year: int) -> bool:
        """
        Updates a book's details by calling the BookInventory's update_book method.
        :param original_book: The original Book object to identify the book to update.
        :return: True if the book was updated successfully, False otherwise.
        """
        return self.inventory.update_book(original_book, title, author, copies, genre, year)


    def find_book(self, book: Book):
        """Show an object of book."""
        return self.inventory.find_book(book)

    # -------------------------------------------------------------------------
    # client action
    # -------------------------------------------------------------------------


    def get_all_clients(self):
        """
        Get the global list of all registered clients.
        """
        return Client.get_all_clients_c()

    @Logger.log_action("loan_book_to_client")
    def loan_book_to_client(self, loaned_book: Book, client: Client) -> bool:
        """
        Loans a book to a client if it is available.
        """
        try:
            self.attach(client)
            book = self.find_book(loaned_book)
            if not client:
                raise ValueError("Client does not exist.")

            if not book:
                raise BookNotFoundError(loaned_book.title)

            if not book.is_available_b():
                self._notify_client(client, f"{book.title} is not available ask to enter waiting list. ")
                self.logger.write_log("Loan Book", f"Error: Book '{book.title}' dont have available copies", "Fail")
                return False

            if str(client) in book.client_list:
                self.logger.write_log("Loan Book", f"Client '{client.name}' already loaned '{book.title}'.", "Fail")
                self._notify_client(client, f"you already had {book.title}")
                return False
            if self.inventory.loan_book(book, client):

                self._notify_client(client, f"you loan {book.title}")
                if str(client) in book.waiting_list:
                    self.inventory.remove_waiting_list(book, client)
                self.logger.write_log("Loan Book", f"Book '{book.title}' loaned to {client.name}.", "Success")
                return True

        except (ValueError, BookNotFoundError) as e:
            self.logger.write_log("Loan Book", str(e), "Fail")
        except Exception as e:
            self.logger.write_log("Loan Book", f"Unexpected error: {e}", "Fail")
        return False

    @Logger.log_action("return_book_from_client")
    def return_book_from_client(self, loaned_book: Book, client: Client):
        """
        Handles returning a book from a client. Updates both the book's and client's state.

        Raises:
            BookNotFoundError: If the book is not found in the library inventory.
            ClientNotFoundError: If the client is not found in the book's client list.
            BookReturnError: If the book cannot be returned.
        """
        try:
            # Find the book in the library inventory
            book: Book = self.find_book(loaned_book)
            if not book:
                raise BookNotFoundError(loaned_book.title)

            # Check if the client is in the book's client list
            if str(client) not in book.client_list:
                self._notify_client(client, f"you doesnt loaned {book.title}")
                raise ClientNotFoundError(client.name, book.title)

            # Attempt to return the book
            if not self.inventory.return_book(book, client):
                raise BookReturnError(book.title, client.name)

            self._notify_client(client, f"you return  {book.title}")
            self.detach(client)
            # Log success
            return True

        except BookNotFoundError as e:
            self.logger.write_log("Return Book", str(e), "Fail")
            raise

        except ClientNotFoundError as e:
            self.logger.write_log("Return Book", str(e), "Fail")
            raise

        except BookReturnError as e:
            self.logger.write_log("Return Book", str(e), "Fail")
            raise

        except Exception as e:
            # Catch unexpected errors and log them
            self.logger.write_log("Return Book", f"Unexpected error: {e}", "Fail")

    def add_to_waiting_list(self, waiting_book: Book, client: Client):
        """
        Adds a client to the waiting list for a specified book.

        :param waiting_book: The Book object for which the client should be added to the waiting list.
        :param client: The Client object to add to the waiting list.
        :raises BookNotFoundError: If the book is not found in the inventory.
        :raises ClientAlreadyInWaitingListError: If the client is already in the book's waiting list.
        """
        try:
            # Find the book in the inventory
            book: Book = self.find_book(waiting_book)
            if not book:
                raise BookNotFoundError(waiting_book.title)
            self.attach(client)
            # Check if the client is already in the waiting list
            if str(client) in book.waiting_list:
                self._notify_client(client, f"you already in {book.title} waiting list")
                raise ClientAlreadyInWaitingListError(client.name, book.title)
            if str(client) in book.client_list:
                self._notify_client(client, f"you currently has {book.title}")
                raise ClientAlreadyInClientListError(client.name, book.title)
            # Add the client to the waiting list
            self.inventory.add_waiting_list_b(book,client)
            book.waiting_list.append(f"{client.name},{client.phone}")
            client.waiting_list.append(book.title)
            self.inventory.load_books()
            # Log success
            self.logger.write_log("Waiting List",
                                  f"Client '{client.name}' added to the waiting list for '{book.title}'.", "INFO")
        except BookNotFoundError as e:
            self.logger.write_log("Waiting List", str(e), "ERROR")
            raise BookNotFoundError(waiting_book.title)
        except ClientAlreadyInWaitingListError as e:
            self.logger.write_log("Waiting List", str(e), "WARNING")
            raise e
        except ClientAlreadyInClientListError as cal_error:
            self.logger.write_log("Waiting List", f"{cal_error}", "Fail")
            raise cal_error
        except Exception as e:
            # Log unexpected errors
            raise RuntimeError(f" {e}")

    def loan_to_next_client(self, loaned_book: Book) -> bool:
        """
        Loans the book to the next client in the waiting list, if available.

        :param loaned_book: The Book object to loan to the next client.
        """
        try:
            # Get the first client in the waiting list
            name, phone = loaned_book.get_first_in_waiting_list()
            if not name or not phone:
                self.logger.write_log("Waiting List", f"No clients in the waiting list for '{loaned_book.title}'.",
                                      "INFO")
                return False

            # Retrieve or create the client object
            client = Client.get_or_create_client(name=name, phone=phone)

            # Loan the book to the client
            if not self.loan_book_to_client(loaned_book, client):
                raise LoanError(loaned_book.title, client.name)

            # Remove the client from the waiting list
            if loaned_book.title in client.waiting_list:
                client.waiting_list.remove(loaned_book.title)
            # Log success
            self.logger.write_log("Loan Book",
                                  f"Book '{loaned_book.title}' loaned to the next client '{client.name}'.", "INFO")
            self.inventory.load_books()
            return True
        except LoanError as le:
            # Log loan failure
            self.logger.write_log("Waiting List", str(le), "ERROR")
            raise

        except ValueError as ve:
            # Log any unexpected value errors
            self.logger.write_log("Waiting List", f"Waiting List Error: {ve}", "ERROR")
            raise

        except Exception as e:
            # Catch any other unexpected errors
            self.logger.write_log("Waiting List", f"Unexpected error: {e}", "ERROR")
            raise RuntimeError(f"An unexpected error occurred while processing the waiting list: {e}")


    # -------------------------------------------------------------------------
    # show
    # -------------------------------------------------------------------------
    def get_books_by_view(self, view: str):
        """
        Fetch books based on the selected view.
        """

        if view == "All Books":
            return self.show_all_books()
        elif view == "Available Books":
            return self.show_available_books()
        elif view == "Loaned Books":
            return self.show_loaned_books()
        elif view == "Popular Books":
            return self.show_popular_books()
        else:
            raise ValueError(f"Invalid view: {view}")

    def show_all_books(self):
        """Show all books."""
        all_books = self.inventory.get_all_books()
        return all_books

    def show_available_books(self):
        """Show available books."""
        avaiable_books = self.inventory.get_all_available_books()
        return avaiable_books

    def show_loaned_books(self):
        """Show loaned books."""
        loaned_books = self.inventory.get_all_loaned_books()
        return loaned_books


    def show_popular_books(self):
        """
        Show and return the 10 most popular books based on the 'popularity' attribute.
        Filters out books with a popularity greater than 10 and returns the top 10.
        """
        try:
            # Convert all books to a DataFrame
            books = self.inventory.get_all_books()
            if not books:
                raise DataUpdateError("No books found in the inventory.")

            df = pd.DataFrame([book.to_dict() for book in books])

            # Validate if 'popularity' exists in the DataFrame
            if 'popularity' not in df.columns:
                raise DataUpdateError("The 'popularity' column is missing in the book data.")

            # Filter the DataFrame to only include books with a popularity >= 10
            filtered_df = df[df['popularity'] >= 10]

            if filtered_df.empty:
                self.logger.write_log("Show Books", "Displayed popular books",
                                      "Fail")
                raise DataUpdateError("No books found with a popularity greater than or equal to 10.")

            # Sort by popularity in descending order and take the top 10
            top_popular_books_df = filtered_df.sort_values(by='popularity', ascending=False).head(10)

            # Convert DataFrame rows back to Book objects
            popular_books = self.dataframe_to_books(top_popular_books_df)

            return popular_books

        except DataUpdateError as due:
            # Log the specific data error
            self.logger.write_log("Popular Books", str(due), "ERROR")
            raise

        except Exception as e:
            # Catch and log unexpected errors
            self.logger.write_log("Popular Books", f"Unexpected error: {e}", "ERROR")
            raise RuntimeError(f"An unexpected error occurred while fetching popular books: {e}")


    def show_books(self, strategy_class, query: str):
        """
        Uses a specific search strategy to find books based on the query.

        Args:
            strategy_class (class): The search strategy class (e.g., TitleSearchStrategy).
            query (str): The search query.

        Returns:
            pd.DataFrame: A DataFrame of books that match the search criteria.
        """
        try:
            # Instantiate the strategy
            strategy = strategy_class()
            # Perform the search using the strategy
            results = self.inventory.search_books(strategy, query)

            # Log the number of results found
            self.logger.write_log(
                    "Search Books",
                    f"Search {query} using {strategy_class.__name__} completed with {len(results)} results.",
                        "Success" if len(results) > 0 else "Fail",
            )
            return results
        except Exception as e:
            self.logger.write_log("Search Books", f"Error during search: {e}", "Fail")
            return pd.DataFrame()  # Return an empty DataFrame in case of an error


    def show_books_by_title(self, title: str):
        """Show books by title."""
        return self.show_books(TitleSearchStrategy, title)

    def show_books_by_author(self, author: str):
        """Show books by author."""
        return self.show_books(AuthorSearchStrategy, author)

    def show_books_by_year(self, year: str):
        """Show books by year."""
        return self.show_books(YearSearchStrategy, year)

    def show_books_by_genre(self, genre: str):
        """Show books by genre."""
        return self.show_books(GenreSearchStrategy, genre)

    def show_books_by_copies(self, copies: int):
        """Show books by copies."""
        return self.show_books(CopiesSearchStrategy, str(copies))

    def sort_books(self, books: list, sort_by: str) -> list:
        """
        Sort books using the appropriate attribute and iterator strategy.
        """
        df = self.books_to_dataframe(books)  # Convert to DataFrame for sorting
        iterator = BookIterator(df)  # Pass DataFrame to the iterator class
        strategy_map = {
            "Title": iterator.iterate_by_title,
            "Author": iterator.iterate_by_author,
            "Genre": iterator.iterate_by_genre,
            "Year": iterator.iterate_by_year,
            "Copies": iterator.iterate_by_copies,
            "popularity": iterator.iterate_by_popularity,
        }
        if sort_by not in strategy_map:
            raise ValueError(f"Invalid sort_by parameter: {sort_by}")

        sorted_df = strategy_map[sort_by]()  # Apply the iterator strategy
        return self.dataframe_to_books(sorted_df)  # Convert back to a list of books

    @staticmethod
    def books_to_dataframe(books: list) -> pd.DataFrame:
        """
        Converts a list of Book objects to a pandas DataFrame.
        """
        return pd.DataFrame([{
            "title": book.title,
            "author": book.author,
            "copies": book.copies,
            "is_loaned": book.is_loaned,
            "loaned_count": book.loaned_count,
            "popularity":book.popularity,
            "genre": book.genre.value,
            "year": book.year,
            'client_list': "|".join(f"{client}" for client in book.client_list),
            'waiting_list': "|".join(f"{client}" for client in book.waiting_list),

        } for book in books])

    @staticmethod
    def dataframe_to_books(df: pd.DataFrame) -> list:
        """
        Converts a pandas DataFrame to a list of Book objects.
        """
        return [

            Book(
                title=row["title"],
                author=row["author"],
                copies=row["copies"],
                is_loaned=row["is_loaned"],
                loaned_count=row["loaned_count"],
                popularity=row["popularity"],
                genre=Genre[row["genre"].replace(" ", "_").upper()],
                year=row["year"],
                client_list = [entry.split(",") for entry in row["client_list"].split("|") if entry.strip()],
                waiting_list = [entry.split(",") for entry in row["waiting_list"].split("|") if entry.strip()]

        )
            for _, row in df.iterrows()
        ]


    def _notify_client(self, client: Client, message: str):
        """Notify a specific client if they are a registered observer."""
        for o in self.observers:
            if str(client) == str(o):
                self.notify(o, message)
                break

    def _upload_observers(self):
        clients = self.get_all_clients()
        for client in clients:
            self.attach(client)

