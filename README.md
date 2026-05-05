# Library Management System

A Python desktop application for managing a library: books, clients, loans, waiting lists, and search. Built with Tkinter for the GUI and pandas for data persistence.

---

## Project Structure

```
libarary/
├── MainLibrary.py              # Entry point — launches the GUI
├── exceptions.py               # All custom exception classes
├── requirements.txt
├── Inventory/
│   ├── Book.py                 # Book model and Genre enum
│   ├── BookFactory.py          # Factory for constructing Book objects
│   └── BookInventory.py        # Singleton inventory backed by books.csv
├── UserManager/
│   ├── User.py                 # Base user with hashed password (werkzeug)
│   ├── Librarian.py            # Controller: loan, return, search, notify
│   └── Client.py               # Observer: receives notifications, persisted in clients.csv
├── NotificationManager/
│   ├── Subject.py              # Subject base class (Observer pattern)
│   └── Observer.py             # Observer interface
├── SearchManager/
│   ├── SearchStrategy.py       # Strategy pattern: title, author, genre, year, copies
│   └── Iterators.py            # Iterator pattern: sort books by various fields
├── LogManager/
│   └── Logger.py               # Singleton logger — writes to library_log.txt
├── LibraryGUI/
│   └── LibraryGUI.py           # Tkinter views: login, main screen, toolbar actions
└── tests/
    └── test_library.py         # pytest suite (no file I/O)
```

---

## Design Patterns

| Pattern   | Where                                   | Purpose                                              |
|-----------|-----------------------------------------|------------------------------------------------------|
| Singleton | `BookInventory`, `Logger`               | One shared inventory and one log file across sessions |
| Factory   | `BookFactory`                           | Centralizes Book construction                        |
| Observer  | `Subject` / `Client` / `Librarian`      | Clients receive real-time loan/return notifications  |
| Strategy  | `SearchStrategy` subclasses             | Interchangeable search algorithms (title, author, …) |
| Iterator  | `BookIterator`                          | Sorted traversal of book collections                 |
| Decorator | `@Logger.log_action`                    | Uniform success/failure logging across all actions   |
| MVC       | `LibraryGUI` / `Librarian` / `BookInventory` | Separates view, controller, and model            |

---

## Requirements

- Python 3.10+
- `pandas` — data persistence via CSV
- `werkzeug` — password hashing
- `pytest` — test runner (dev only)

Install dependencies:

```bash
pip install -r requirements.txt
```

---

## Running the Application

```bash
python MainLibrary.py
```

The app creates `UserManager/users.csv` and `UserManager/clients.csv` on first run. Place `Inventory/books.csv` in the `Inventory/` directory before launching (or add books via the GUI).

---

## Running Tests

```bash
pytest tests/
```

Tests use in-memory DataFrames — no CSV files required.

---

## Runtime Data Files

| File                          | Description                          |
|-------------------------------|--------------------------------------|
| `Inventory/books.csv`         | Book inventory (created on first add) |
| `UserManager/users.csv`       | Registered librarians                |
| `UserManager/clients.csv`     | Client loan and waiting list state   |
| `library_log.txt`             | System action log                    |
| `UserManager/client_history`  | Per-client notification history      |

---

## Features

- **Book management** — add, remove, update books; track copies, loans, and popularity
- **Search** — exact and partial matching by title, author, genre, year, or copy count
- **Loan and return** — borrow a book; auto-loan to next in waiting list on return
- **Waiting list** — join a queue when no copies are available
- **Client notifications** — clients are notified on loan, return, and availability changes
- **Sorted views** — all books, available only, loaned only, top-10 popular
- **Secure login** — passwords hashed with pbkdf2:sha256 via werkzeug
