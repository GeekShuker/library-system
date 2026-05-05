

class BookInventoryError(Exception):
    """Base class for all book inventory exceptions."""
    pass

class FileNotFound(BookInventoryError):
    """Raised when the CSV file is not found."""
    pass

class DataUpdateError(BookInventoryError):
    """Raised when there is an error updating the book data."""
    pass

class DataSaveError(BookInventoryError):
    """Raised when there is an error saving data to the CSV file."""
    pass

class InvalidBookData(BookInventoryError):
    """Raised when the input book data is invalid or incomplete."""
    pass

class UserException(Exception):
    """Custom exception class for User-related errors."""
    def __init__(self, message):
        super().__init__(message)

class ClientDataFormatError(Exception):
    """Exception raised for errors in the format of the client data file."""
    def __init__(self, missing_fields):
        self.message = f"Client data file is missing required fields: {missing_fields}"
        super().__init__(self.message)

class BookRemovalError(BookInventoryError):
    """Exception raised when a book cannot be removed due to specific conditions."""
    def __init__(self, book_title, message="Unable to remove the book."):
        super().__init__(f"{message} Book: '{book_title}'")

class BookNotFoundError(BookInventoryError):
    """Exception raised when a book is not found in the inventory."""
    def __init__(self, book_title):
        super().__init__(f"Book '{book_title}' not found in the inventory.")

class LoanError(BookInventoryError):
    """Exception raised when there is an error during the loan process."""
    def __init__(self, book_title, message="Unable to loan the book."):
        super().__init__(f"{message} Book: '{book_title}'")

class ClientNotFoundError(Exception):
    def __init__(self, client_name, book_title):
        super().__init__(f"Client '{client_name}' not found in the loaned books list for '{book_title}'.")

class BookReturnError(Exception):
    def __init__(self, book_title, client_name):
        super().__init__(f"Failed to return book '{book_title}' for client '{client_name}'.")

class ClientAlreadyInWaitingListError(Exception):
    def __init__(self, client_name, book_title):
        super().__init__(f"Client '{client_name}' is already in the waiting list for '{book_title}'.")

class ClientAlreadyInClientListError(Exception):
    def __init__(self, client_name, book_title):
        super().__init__(f"Client '{client_name}' is already in the client list for '{book_title}'.")

