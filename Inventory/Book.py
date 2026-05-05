from enum import Enum



class Genre(Enum):
    ADVENTURE = "Adventure"
    CLASSIC = "Classic"
    DYSTOPIAN = "Dystopian"
    EPIC_POETRY = "Epic Poetry"
    FANTASY = "Fantasy"
    FICTION = "Fiction"
    GOTHIC_FICTION = "Gothic Fiction"
    GOTHIC_ROMANCE = "Gothic Romance"
    HISTORICAL_FICTION = "Historical Fiction"
    MODERNISM = "Modernism"
    PHILOSOPHY = "Philosophy"
    PSYCHOLOGICAL_DRAMA = "Psychological Drama"
    REALISM = "Realism"
    ROMANCE = "Romance"
    SATIRE = "Satire"
    SCIENCE_FICTION = "Science Fiction"
    TRAGEDY = "Tragedy"


class Book():
    def __init__(self, title, author, copies, is_loaned, loaned_count, genre: Genre, year, popularity, client_list=None,
                 waiting_list=None):

        self.title = title
        self.author = author
        self.copies = copies
        self.is_loaned = is_loaned
        self.loaned_count = loaned_count
        self.genre = genre
        self.year = year
        self.popularity = popularity

        self.client_list = client_list if isinstance(client_list, list) else []
        self.waiting_list = waiting_list if isinstance(waiting_list, list) else []

    def to_dict(self):
        return {
            "title": self.title,
            "author": self.author,
            "copies": self.copies,
            'is_loaned': "Yes" if self.is_loaned else "No",
            "loaned_count": self.loaned_count,
            "genre": self.genre.value,
            "year": self.year,
            "popularity": self.popularity,

            "client_list": "|".join(f"{client.name},{client.phone}" for client in self.client_list),
            "waiting_list": "|".join(f"{client.name},{client.phone}" for client in self.waiting_list),

        }

    def is_available_b(self):
        """
        Checks if there is at least 1 copy available.
        """
        return (self.copies - self.loaned_count) > 0

    def get_first_in_waiting_list(self):
        """
        Get the first client in the waiting list, or None if the list is empty.
        """
        # Assuming the waiting list stores strings in the format "name,phone"
        first_client_info = self.waiting_list[0].split(",")
        if len(first_client_info) < 2:
            return None,None # Handle cases where the data might be incomplete

        client_name, client_phone = first_client_info[0], first_client_info[1]

        return client_name, client_phone

    def __str__(self):
        return (f"{self.title} by {self.author} ({self.year}), "
                f"Genre: {self.genre}, ")

    def __hash__(self):
        return hash((self.title, self.author, self.copies, self.genre, self.year))

    def __eq__(self, other):
        if not isinstance(other, Book):
            return False
        return (self.title == other.title and
                self.author == other.author and
                self.genre == other.genre and
                self.year == other.year)


