import os
import pandas as pd
from Inventory.Book import Book, Genre
from UserManager.Client import Client
from exceptions import FileNotFound, InvalidBookData, DataSaveError, ClientDataFormatError


class BookFactory:
    """
    Factory responsible for creating Book objects and loading books from CSV files using pandas.
    """
    @staticmethod
    def create_book(title: str, author: str, copies: int, is_loaned: bool, loaned_count: int, genre: Genre, year: int,popularity:int, client_list, waiting_list) -> Book:
        return Book(
            title=title,
            author=author,
            copies=copies,
            is_loaned=is_loaned,
            loaned_count=loaned_count,
            genre=genre,
            year=year,
            popularity=popularity,

            client_list=client_list if client_list is not None else [],
            waiting_list = waiting_list if waiting_list is not None else [],
        )

    @staticmethod
    def load_books_from_csv(books_csv):
        """
        Loads books from a CSV file and returns a list of Book objects.
        """

        books = []
        try:

            try:
                # Read the CSV file into a DataFrame
                df = pd.read_csv(books_csv).fillna("") # Fill NaN values with empty strings for processing
            except FileNotFoundError:
                raise FileNotFound("CSV file 'books.csv' not found in Inventory.")

            for _, row in df.iterrows():
                try:
                    # Parse fields with defaults for missing values
                    title = str(row.get('title')).strip()
                    author = str(row.get('author')).strip()
                    copies = int(row.get('copies'))
                    loaned_count = int(row.get('loaned_count'))
                    genre = Genre[row.get('genre').replace(" ", "_").upper()] if row.get('genre') else None
                    year = int(row.get('year'))
                    popularity = int(row.get('popularity'))

                    client_list = [parse_client_data(entry) for entry in row["client_list"].split("|") if entry.strip()]
                    waiting_list = [parse_client_data(entry) for entry in row["waiting_list"].split("|") if entry.strip()]


                    # Skip rows with critical missing fields
                    if not title or not author or genre is None:
                        raise InvalidBookData("Missing critical book data like title, author, or genre.")

                    # Create the book with the parsed data
                    book = BookFactory.create_book(
                        title=title,
                        author=author,
                        copies=copies,
                        is_loaned= True if int(row.get('loaned_count')) > 0 else False,
                        loaned_count=loaned_count,
                        genre=genre,
                        year=year,
                        popularity= popularity,

                        client_list=client_list,
                        waiting_list=waiting_list,
                    )

                    books.append(book)
                except KeyError as e:
                    raise InvalidBookData(f"Critical key missing in data: {e}")
        except FileNotFound:
            raise FileNotFound(f"CSV file {books_csv} not found in Inventory.")
        except InvalidBookData:
            raise InvalidBookData("Missing critical book data like title, author, or genre.")
        except Exception as e:
            print(f"Error occurred while reading 'books.csv': {e}")
        return books


    def save_book_to_csv(book: Book,books_csv):

        try:
            file_path = books_csv
            # Load the existing data if the file exists, otherwise create an empty DataFrame
            if os.path.exists(file_path):
                df = pd.read_csv(file_path)
            else:
                df = pd.DataFrame(
                    columns=['title', 'author', 'copies', 'is_loaned', 'loaned_count', 'genre', 'year', 'popularity',
                             'client_list', 'waiting_list'])

            # Create a mask to check if the book exists (by title and author)
            mask = (df['title'] == book.title) & (df['author'] == book.author)

            if mask.any():
                # Book exists, update the copies by adding the new copies to existing ones
                df.loc[mask, 'copies'] = df.loc[mask, 'copies'] + int(book.copies)
            else:
                # Convert the Book object into a dictionary and append it
                book_data = {
                    'title': book.title,
                    'author': book.author,
                    'copies': int(book.copies),
                    'is_loaned': "Yes" if int(book.loaned_count) > 0 else "No",
                    'loaned_count': int(book.loaned_count),
                    'genre': book.genre.value,
                    'year': book.year,
                    'popularity': book.popularity,
                    'client_list': "|".join(f"{client.name},{client.phone}" for client in book.client_list),
                    'waiting_list': "|".join(f"{client.name},{client.phone}" for client in book.waiting_list),
                }
                # Append the new book data to the DataFrame
                df = pd.concat([df, pd.DataFrame([book_data])], ignore_index=True)

            # Write the DataFrame to the CSV file
            df.to_csv(file_path, index=False)


        except Exception as e:
            raise DataSaveError(f"Error occurred while saving to 'books.csv': {e}")


def parse_client_data(client_data):
    try:
        name, phone = client_data.split(",")
        return Client(name.strip(), phone.strip())
    except ValueError:
        raise ClientDataFormatError(f"Invalid client data format: {client_data}")

