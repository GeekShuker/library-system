import tkinter as tk
from tkinter import messagebox, ttk

from Inventory.Book import  Book
from UserManager.Client import Client
from Inventory.Book import Genre
from UserManager.Librarian import Librarian
from UserManager.User import User
from LogManager.Logger import Logger
from exceptions import ClientAlreadyInWaitingListError, BookNotFoundError, ClientAlreadyInClientListError


class LibraryGUI:

    # -------------------------------------------------------------------------
    # 1. Initialization and Setup
    # -------------------------------------------------------------------------

    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Library Management System")
        self.root.geometry("1200x800")
        self.logger = Logger()


        self.initialize_toolbar()

        self.current_user = None  # To track the logged-in user (Librarian)
        self.search_iterator = None  # Iterator for search results
        self.current_book = None  # To store the current book during navigation

        self.initialize_gui()

    def initialize_gui(self):
        self.login_frame = tk.Frame(self.root)
        self.main_menu_frame = tk.Frame(self.root)
        self.Add_management_frame = tk.Frame(self.root)
        self.search_frame = tk.Frame(self.root)
        self.loan_return_frame = tk.Frame(self.root)
        self.book_view_frame = tk.Frame(self.root)
        self.waiting_list_frame = tk.Frame(self.root)
        self.client_management_frame = tk.Frame(self.root)  # Ensure this is initialized

        self.status_bar = tk.Label(self.root, text="", bd=1, relief=tk.SUNKEN, anchor="w")
        self.status_bar.pack(side=tk.BOTTOM, fill=tk.X)

        # Centralized Treeview
        self.result_tree = ttk.Treeview(
            self.root,
            columns=("Title", "Author", "Genre", "Year", "Copies", "is loaned","loaned count","popularity","client list","waiting list"),
            show="headings"
        )
        for col in ("Title", "Author", "Genre", "Year", "Copies", "is loaned","loaned count","popularity","client list","waiting list"):
            self.result_tree.heading(col, text=col)
            self.result_tree.column(col, anchor="center")
        self.result_tree.pack(fill=tk.BOTH, expand=True)  # Initially hidden
        self.result_tree.pack_forget()



        self.show_login_frame()

    def clear_frames(self):
        """
        Clears all frames and their widgets from the GUI.
        """
        frames = [
            self.login_frame,
            self.main_menu_frame,
            self.Add_management_frame,
            self.search_frame,
            self.loan_return_frame,
            self.book_view_frame,
            self.client_management_frame,
            self.waiting_list_frame,
        ]

        for frame in frames:
            if frame:
                for widget in frame.winfo_children():
                    widget.destroy()
                frame.pack_forget()

        self.result_tree.pack_forget()  # Hide Treeview

    def show_toolbar(self, show=True):
        if show:
            self.toolbar_frame.pack(side=tk.TOP, fill=tk.X)  # Ensure it remains at the top
        else:
            self.toolbar_frame.pack_forget()  # Temporarily remove the toolbar from view

    def initialize_toolbar(self):
        self.toolbar_frame = tk.Frame(self.root, bg="lightgray", relief=tk.RAISED, bd=2)
        self.toolbar_frame.pack(side=tk.TOP, fill=tk.X)

        button_style = {"bg": "lightgray", "relief": tk.FLAT, "width": 12}

        tk.Button(
            self.toolbar_frame, text="Add Book",
            command=self.Add_book_management_frame, **button_style
        ).grid(row=0, column=0, sticky="ew")

        tk.Button(
            self.toolbar_frame, text="Remove Book",
            command=lambda: self.remove_selected_book(self.result_tree), **button_style
        ).grid(row=0, column=1, sticky="ew")

        tk.Button(
            self.toolbar_frame, text="Lend Book",
            command=lambda: self.loan_selected_book(self.result_tree), **button_style
        ).grid(row=0, column=2, sticky="ew")

        tk.Button(
            self.toolbar_frame, text="Return Book",
            command=lambda: self.return_selected_book(self.result_tree), **button_style
        ).grid(row=0, column=3, sticky="ew")

        tk.Button(
            self.toolbar_frame, text="Update Book",
            command=lambda: self.update_selected_book(self.result_tree), **button_style
        ).grid(row=0, column=4, sticky="ew")

        tk.Button(
            self.toolbar_frame, text="Enter waiting list",
            command=lambda: self.enter_waiting_list(self.result_tree), **button_style
        ).grid(row=0, column=5, sticky="ew")

        tk.Button(
            self.toolbar_frame, text="Back",
            command=self.show_main_menu_frame, **button_style
        ).grid(row=0, column=6, sticky="ew")




    # -------------------------------------------------------------------------
    # 2. Authentication (Login and Registration)
    # -------------------------------------------------------------------------
    def login(self, username, password):
        """
        Handles user login and sets up the current session for a verified user.
        """
        if not username or not password:
            message = "Username cannot be empty." if not username else "Password cannot be empty."
            if not password and not username:
                message = "Username and Password  cannot be empty."
            messagebox.showerror("Login Error", message)
            self.logger.write_log("Login", f"Login attempt failed: {'username' if not username else 'password'} empty.",
                                  "Fail")
            return

        try:
            if User.verify_user(username, password):
                self.current_user = Librarian(username, password)
                self.logger.write_log("Login", f"Librarian '{username}' logged in successfully.", "Success")
                messagebox.showinfo("Login Successful", f"Welcome, {username}!")
                self.set_status_message(f"Logged in as {username}")
                self.show_toolbar(True)  # Show the toolbar after successful login
                self.show_main_menu_frame()
            else:
                messagebox.showerror("Login Error", "Invalid username or password.")
                self.logger.write_log("Login", f"Failed login attempt for username: {username}", "Fail")
        except FileNotFoundError:
            messagebox.showerror("Login Error", "User data file not found.")
            self.logger.write_log("Login", "User data file not found.", "Fail")
        except Exception as e:
            messagebox.showerror("Login Error", "An unexpected error occurred during login.")
            self.logger.write_log("Login",  str(e), "Fail")

    def register(self, username, password):
        """
        Registers a new librarian, ensuring no duplicate usernames exist.
        """
        if not username or not password:
            message = "Username cannot be empty." if not username else "Password cannot be empty."
            if not password and not username:
                message = "Username and Password  cannot be empty."
            messagebox.showerror("Register Error", message)
            self.logger.write_log("Register",
                                  f"Register attempt failed: {'username' if not username else 'password'} empty.",
                                  "Fail")
            return

        try:
            if User.check_user(username, password):
                messagebox.showerror("Registration Error", f"Username '{username}' already exists.")
                self.logger.write_log("Register", f"Registration failed: Username '{username}' already exists.",
                                      "Info")
                return

            Librarian.save_user(username, password)
            self.logger.write_log("Register", f"Librarian '{username}' registered successfully.", "INFO")
            messagebox.showinfo("Registration Successful", f"Librarian '{username}' registered successfully.")
        except FileNotFoundError:
            messagebox.showerror("Registration Error", "User data file not found.")
            self.logger.write_log("Register", "User data file not found.", "ERROR")
        except Exception as e:
            messagebox.showerror("Registration Error", "An unexpected error occurred during registration.")
            self.logger.write_log("Register", str(e), "ERROR")

    def show_login_frame(self):
        self.clear_frames()
        self.login_frame.pack()
        self.show_toolbar(False)  # Ensure the toolbar is hidden in the login frame

        tk.Label(self.login_frame, text="Username:").grid(row=0, column=0, padx=5, pady=5)
        username_entry = tk.Entry(self.login_frame)
        username_entry.grid(row=0, column=1, padx=5, pady=5)

        tk.Label(self.login_frame, text="Password:").grid(row=1, column=0, padx=5, pady=5)
        password_entry = tk.Entry(self.login_frame,show="*")
        password_entry.grid(row=1, column=1, padx=5, pady=5)

        tk.Button(self.login_frame, text="Login",command=lambda: self.login(username_entry.get(), password_entry.get())).grid(row=2, column=0,columnspan=2, pady=10)
        tk.Button(self.login_frame, text="Register",command=lambda: self.register(username_entry.get(), password_entry.get())).grid(row=3, column=0, columnspan=4, pady=15)

    def logout(self):
        try:
            self.current_user = None
            self.logger.write_log("Logout", "User logged out.", "INFO")
            self.set_status_message("Logged out successfully.")
            self.show_login_frame()
            self.show_toolbar(False)  # Hide the toolbar when logged out
        except Exception as e:
            self.logger.write_log("Logout", f"Unexpected error during logout: {e}", "ERROR")
            messagebox.showerror("Logout Error", f"An unexpected error occurred: {e}")

    # -------------------------------------------------------------------------
    # 3. Main Navigation Frames
    # -------------------------------------------------------------------------

    def show_main_menu_frame(self):
        self.clear_frames()
        self.main_menu_frame.pack(fill=tk.BOTH, expand=True)

        tk.Button(self.main_menu_frame, text="Search Books", command=self.show_search_frame).pack(pady=5)
        tk.Button(self.main_menu_frame, text="View Books", command=self.show_book_view_frame).pack(pady=5)
        tk.Button(self.main_menu_frame, text="Manage Clients", command=self.show_client_management_frame).pack(pady=5)
        tk.Button(self.main_menu_frame, text="Logout", command=self.logout).pack(pady=5)

    def show_search_frame(self):
        self.clear_frames()
        self.search_frame.pack(fill=tk.BOTH, expand=True)

        # Setting up the TreeView for displaying search results
        self.result_tree = ttk.Treeview(self.search_frame, columns=(
        "Title", "Author", "Genre", "Year", "Copies", "is loaned", "loaned count", "popularity","client list","waiting list"), show="headings")
        self.result_tree.grid(row=3, column=0, columnspan=2, padx=5, pady=10, sticky="nsew")

        # Configure columns
        for col in ("Title", "Author", "Genre", "Year", "Copies", "is loaned", "loaned count", "popularity","client list","waiting list"):
            self.result_tree.heading(col, text=col)
            self.result_tree.column(col, anchor="center", stretch=tk.YES, minwidth=100, width=100)

        # Setup labels and inputs for search criteria
        tk.Label(self.search_frame, text="Search By:").grid(row=0, column=0, padx=(5, 2), pady=(5, 2), sticky="e")
        self.search_var = tk.StringVar(value="Title")
        search_menu = ttk.Combobox(self.search_frame, textvariable=self.search_var,values=["Title", "Author", "Genre", "Year", "Copies"])
        search_menu.grid(row=0, column=1, padx=(2, 5), pady=(5, 2), sticky="w")

        # Query label and dynamic input setup
        tk.Label(self.search_frame, text="Query:").grid(row=1, column=0, padx=(5, 2), pady=(2, 5), sticky="e")
        self.query_entry_frame = tk.Frame(self.search_frame)
        self.query_entry_frame.grid(row=1, column=1, padx=(2, 5), pady=(2, 5), sticky="w")

        self.query_entry = tk.Entry(self.query_entry_frame)
        self.query_entry.pack(fill=tk.BOTH, expand=True)

        # Action buttons
        action_frame = tk.Frame(self.search_frame)
        action_frame.grid(row=2, column=0, columnspan=2, pady=10)
        tk.Button(action_frame, text="Search", command=self.perform_search).grid()

        # Dynamic replacement for Genre dropdown if the search is for genres
        def update_query_input(*args):
            # Clear existing widgets in the query entry frame
            for widget in self.query_entry_frame.winfo_children():
                widget.destroy()

            # Dynamically create the appropriate input widget based on the search type
            if self.search_var.get() == "Genre":
                self.genre_var = tk.StringVar(value="")
                genre_dropdown = ttk.Combobox(self.query_entry_frame, textvariable=self.genre_var,
                                              values=[g.value for g in Genre])
                genre_dropdown.pack(fill=tk.BOTH, expand=True)
            else:
                self.query_entry = tk.Entry(self.query_entry_frame)
                self.query_entry.pack(fill=tk.BOTH, expand=True)

        self.search_var.trace("w", update_query_input)

    def show_book_view_frame(self):
        self.clear_frames()
        self.book_view_frame.pack(fill=tk.BOTH, expand=True)

        # Heading
        tk.Label(self.book_view_frame, text="Books in Inventory", font=("Arial", 18)).pack(pady=10)

        # Dropdown for selecting the view
        view_var = tk.StringVar(value="All Books")
        view_menu = tk.OptionMenu(
            self.book_view_frame,
            view_var,
            "All Books",
            "Available Books",
            "Loaned Books",
            "Popular Books",
            command=lambda view: self.update_book_tree(self.result_tree, view, sort_var.get())
        )
        view_menu.pack(pady=10)

        # Dropdown for sorting
        sort_var = tk.StringVar(value="Title")
        sort_menu = tk.OptionMenu(
            self.book_view_frame,
            sort_var,
            "Title",
            "Author",
            "Genre",
            "Year",
            "Copies",
            "popularity",
            command=lambda sort: self.update_book_tree(self.result_tree, view_var.get(), sort)
        )
        sort_menu.pack(pady=10)


        # Use the centralized Treeview
        self.result_tree = ttk.Treeview(
            self.book_view_frame,
            columns=("Title", "Author", "Genre", "Year", "Copies", "is loaned","loaned count","popularity","client list","waiting list"),
            show="headings"
        )
        self.result_tree.pack(fill=tk.BOTH, expand=True)


        # Define headings
        for col in ("Title", "Author", "Genre", "Year", "Copies", "is loaned","loaned count","popularity","client list","waiting list"):
            self.result_tree.heading(col, text=col)
            self.result_tree.column(col, anchor="center", stretch=tk.YES, minwidth=100, width=100)

        # Fetch and display all books by default
        self.update_book_tree(self.result_tree, "All Books", "Title")

    def show_client_management_frame(self):
        """
        Displays the client management frame.
        """
        self.clear_frames()  # Clear previous frames
        self.client_management_frame.pack(fill=tk.BOTH, expand=True)

        tk.Label(self.client_management_frame, text="Client Management", font=("Arial", 16)).pack(pady=10)

        # Create a Treeview style with custom row height
        style = ttk.Style()
        style.configure("Treeview", rowheight=70)  # Adjust row height (increase this for taller rows)

        # Treeview for displaying clients
        columns = ("Name", "Phone", "Loaned Books", "Waiting List")
        tree = ttk.Treeview(self.client_management_frame, columns=columns, show="headings", style="Treeview")
        tree.pack(fill=tk.BOTH, expand=True)

        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, anchor="center")

        # Load and display client data
        try:
            clients = self.current_user.get_all_clients()

            for client in clients:
                loaned_books = "\n".join(
                    book.title if hasattr(book, "title") and isinstance(book.title, str) else str(book)
                    for book in set(client.loaned_books)
                )
                waiting_list = ", ".join(
                    book.title if hasattr(book, "title") and isinstance(book.title, str) else str(book)
                    for book in set(client.waiting_list)
                )

                # Insert client data into the Treeview
                tree.insert("", "end", values=(client.name, client.phone, loaned_books, waiting_list))
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load client data: {e}")
            self.logger.write_log("load client", f"Failed to load client data: {e}","Error")

    def Add_book_management_frame(self):
        self.clear_frames()
        self.Add_management_frame.pack()

        tk.Label(self.Add_management_frame, text="Title:").grid(row=0, column=0, padx=5, pady=5)
        title_entry = tk.Entry(self.Add_management_frame)
        title_entry.grid(row=0, column=1, padx=5, pady=5)

        tk.Label(self.Add_management_frame, text="Author:").grid(row=1, column=0, padx=5, pady=5)
        author_entry = tk.Entry(self.Add_management_frame)
        author_entry.grid(row=1, column=1, padx=5, pady=5)

        tk.Label(self.Add_management_frame, text="Genre:").grid(row=2, column=0, padx=5, pady=5)
        genre_var = tk.StringVar()
        genre_menu = ttk.Combobox(self.Add_management_frame, textvariable=genre_var, values=[g.value for g in Genre])
        genre_menu.grid(row=2, column=1, padx=5, pady=5)

        tk.Label(self.Add_management_frame, text="Year:").grid(row=3, column=0, padx=5, pady=5)
        year_entry = tk.Entry(self.Add_management_frame)
        year_entry.grid(row=3, column=1, padx=5, pady=5)

        tk.Label(self.Add_management_frame, text="Copies:").grid(row=4, column=0, padx=5, pady=5)
        copies_entry = tk.Entry(self.Add_management_frame)
        copies_entry.grid(row=4, column=1, padx=5, pady=5)

        tk.Button(self.Add_management_frame, text="Add Book", command=lambda: self.add_book(
            title_entry.get(),
            author_entry.get(),
            copies_entry.get(),
            genre_var.get(),
            year_entry.get()
        )).grid(row=5, column=1, pady=5)

    # -------------------------------------------------------------------------
    # 4. Action Handlers
    # -------------------------------------------------------------------------
    def add_book(self, title, author, copies, genre, year):
        """
        Handles adding a book to the inventory.
        """
        try:
            # Validate inputs
            self.validate_book_inputs(title, author, year, copies, genre)

            # Convert genre to Enum
            genre_enum = Genre[genre.replace(" ", "_").upper()]

            # Add the book
            success = self.current_user.add_book(title, author, int(copies), genre_enum, int(year))
            if success:
                self.logger.write_log("Add Book", f"Book '{title}' added successfully.", "INFO")
                messagebox.showinfo("Success", f"Book '{title}' added successfully.")
                self.show_main_menu_frame()
            else:
                raise ValueError(f"Failed to add book '{title}'.")

        except Exception as e:
            self.logger.write_log("Add Book", f"Error adding book: {e}", "ERROR")
            messagebox.showerror("Fail", f"Failed to add book: {e}")

    def remove_selected_book(self, tree):
        book = self.get_selected_book(tree)
        if not book:
            return

        if messagebox.askyesno("Confirm", f"Are you sure you want to remove '{book.title}'?"):
            if self.current_user.remove_book(book):
                self.logger.write_log("Remove Book", f"Book '{book.title}' removed successfully.", "INFO")
                messagebox.showinfo("Success", f"Book '{book.title}' removed successfully.")
                self.update_book_tree(tree, "All Books", "Title")  # Refresh Treeview
            else:
                messagebox.showerror("Error", f"client list of  '{book.title}' isnt empty message been sent to return .")

    def update_selected_book(self, tree):
        book = self.get_selected_book(tree)
        if not book:
            return

        # Create a popup for updating the book
        update_window = tk.Toplevel(self.root)
        update_window.title(f"Update Book: {book.title}")

        tk.Label(update_window, text="Title:").grid(row=0, column=0, padx=5, pady=5)
        title_entry = tk.Entry(update_window)
        title_entry.insert(0, book.title)
        title_entry.grid(row=0, column=1, padx=5, pady=5)

        tk.Label(update_window, text="Author:").grid(row=1, column=0, padx=5, pady=5)
        author_entry = tk.Entry(update_window)
        author_entry.insert(0, book.author)
        author_entry.grid(row=1, column=1, padx=5, pady=5)

        tk.Label(update_window, text="Genre:").grid(row=2, column=0, padx=5, pady=5)
        genre_var = tk.StringVar(value=book.genre.value)
        genre_menu = ttk.Combobox(update_window, textvariable=genre_var, values=[g.value for g in Genre])
        genre_menu.grid(row=2, column=1, padx=5, pady=5)

        tk.Label(update_window, text="Year:").grid(row=3, column=0, padx=5, pady=5)
        year_entry = tk.Entry(update_window)
        year_entry.insert(0, book.year)
        year_entry.grid(row=3, column=1, padx=5, pady=5)

        tk.Label(update_window, text="Copies:").grid(row=4, column=0, padx=5, pady=5)
        copies_entry = tk.Entry(update_window)
        copies_entry.insert(0, book.copies)
        copies_entry.grid(row=4, column=1, padx=5, pady=5)

        def save_updates():
            try:
                updated_title = title_entry.get().strip()
                updated_author = author_entry.get().strip()
                updated_genre = Genre[genre_var.get().replace(" ", "_").upper()]
                updated_year =  int(year_entry.get().strip())
                updated_copies = int(copies_entry.get().strip())

                # Validate inputs
                if not updated_title or not updated_author:
                    self.logger.write_log("Add Book","Add Book fail: Title and Author cannot be empty. ", "ERROR")
                    raise ValueError("Title and Author cannot be empty.")
                if updated_copies <= 0 or updated_copies.is_integer() is False:
                    self.logger.write_log("Add Book","Add Book fail: Copies must be a non-negative integer. ", "ERROR")
                    raise ValueError("Copies must be a non-negative integer.")
                if not year_entry.get().isnumeric():
                    self.logger.write_log("Add Book", "Add Book failed: Year must be an integer.", "ERROR")
                    raise ValueError("Year must be an integer.")
                if not copies_entry.get().isnumeric():
                    self.logger.write_log("Add Book", "Add Book failed: Copies must be an integer.", "ERROR")
                    raise ValueError("Copies must be an integer.")

                # Call the Librarian's update_book method
                success = self.current_user.update_book(
                    book, updated_title, updated_author, updated_copies, updated_genre, updated_year
                )
                if success:
                    messagebox.showinfo("Success", f"Book '{updated_title}' updated successfully.")
                    self.logger.write_log("Add Book","Add Book Success", "Success")
                    update_window.destroy()
                    # Refresh the Treeview
                    self.update_book_tree(tree, "All Books", "Title")
                else:
                    self.logger.write_log("Add Book","Add Book fail:", "ERROR")
                    messagebox.showerror("Error", "Failed to update the book.")

            except ValueError as e:
                messagebox.showerror("Error", str(e))
            except Exception as e:
                messagebox.showerror("Error", f"An unexpected error occurred: {e}")

        tk.Button(update_window, text="Save", command=save_updates).grid(row=5, column=0, columnspan=2, pady=10)

    def loan_selected_book(self, tree):
        """
        Loans a book to a client after selecting it from the Treeview.
        Handles GUI updates and logs the transaction.
        """
        book = self.get_selected_book(tree)
        if not book:
            return

        # Prompt for client details
        client_info = self.prompt_for_client_details()
        if not client_info:
            messagebox.showerror("Error", f"client '{client_info}' not found.")
            return

        client_name, client_phone = client_info
        client = Client.get_or_create_client(client_name, client_phone)


        # Attempt to loan the book
        if self.current_user.loan_book_to_client(book, client):
            messagebox.showinfo("Success", f"Book '{book.title}' loaned to {client_name}.")
            self.update_book_tree(tree, "All Books", "Title")  # Refresh the Treeview
        else:
            messagebox.showwarning("Unavailable", f"'{book.title}' is not available for loan.")

    def return_selected_book(self, tree=None):
        """
        Handles the return of a book by either `Treeview` selection or title.
        """
        try:
            # Determine the book to return
            if tree:
                book = self.get_selected_book(tree)
                if not book:
                    return
            else:
                raise ValueError("Either 'tree' or 'title' must be provided.")

            # Prompt for client details
            client_info = self.prompt_for_client_details()
            if not client_info:
                messagebox.showerror("Error", f"client '{client_info}' not found.")
                return

            client_name, client_phone = client_info
            client = Client.get_or_create_client(client_name, client_phone)

            # Process the return
            if self.current_user.return_book_from_client(book, client):
                self.logger.write_log("Return Book", f"Book '{book.title}' returned by {client_name}.", "Success")
                messagebox.showinfo("Success", f"Book '{book.title}' returned by {client_name}.")
                self.update_book_tree(tree, "All Books", "Title")

                # Check if there is a waiting list and loan the book to the next client if applicable
                nextbook = self.current_user.find_book(book)
                if nextbook.waiting_list:
                    # Get the first client in the waiting list
                   if self.current_user.loan_to_next_client(nextbook):
                       messagebox.showinfo("Success", f"Book '{book.title}' loaned to the next client."),
                       # Refresh Treeview if applicable
                       self.update_book_tree(tree, "All Books", "Title")



            else:
                messagebox.showerror("Error", f"Failed to return the book '{book.title}'.")

        except Exception as e:
            self.logger.write_log("Return Book", f"Error returning book: {e}", "ERROR")
            messagebox.showerror("Error", f"Failed to return book: {e}")

    def enter_waiting_list(self, tree):
        """
        Adds a client to the waiting list for the selected book from the Treeview.
        """
        # Get the selected book from the Treeview
        book = self.get_selected_book(tree)
        if not book:
            raise

        # Prompt for client details
        client_info = self.prompt_for_client_details()
        if not client_info:
            messagebox.showerror("Error", "Client information is required.")
            return

        # Extract client name and phone details
        client_name, client_phone = client_info
        client = Client.get_or_create_client(client_name, client_phone)

        try:
            # Attempt to add the client to the waiting list
            self.current_user.add_to_waiting_list(book, client)
            self.logger.write_log("Waiting List", f"Added {client_name} to the waiting list for '{book.title}'.","Succes")
            messagebox.showinfo("Success", f"Client '{client_name}' added to the waiting list for '{book.title}'.")
        except BookNotFoundError as bnf_error:
            self.logger.write_log("Waiting List", str(bnf_error), "ERROR")
            messagebox.showerror("Error", f"Book not found: {bnf_error}")
        except ClientAlreadyInWaitingListError as cl_error:
            messagebox.showwarning("Duplicate Entry", f"{cl_error}")
        except ClientAlreadyInClientListError as cal_error:
            messagebox.showerror("Fail", f"{cal_error}")

        except Exception as e:
            self.logger.write_log("Waiting List", f"Unexpected error: {e}", "ERROR")
            messagebox.showerror("Error", f"An unexpected error occurred: {e}")

    def update_book_tree(self, tree, view, sort_by=None):
        """
        Updates the TreeView with books based on the view and sort criteria.
        """
        tree.delete(*tree.get_children())  # Clear the TreeView
        try:
            # Fetch books via the Librarian
            books = self.current_user.get_books_by_view(view)
            # Sort books via Librarian
            if sort_by:
                books = self.current_user.sort_books(books, sort_by)
            self.logger.write_log("Show Books", f"Displayed {view} by {sort_by}",
                                  "Success" if books.__len__() > 0 else "Failed")
            # Populate TreeView with sorted books
            for book in books:
                tree.insert("", "end", values=(
                    book.title,
                    book.author,
                    book.genre.value,
                    book.year,
                    book.copies,
                    "Yes" if book.loaned_count > 0 else "No",
                    book.loaned_count,
                    book.popularity,
                    book.client_list,
                    book.waiting_list
                ))

        except Exception as e:
            messagebox.showerror("Error", f"Failed to update book list: {e}")

    def perform_search(self):
        """
        Executes a search based on the selected criteria and query entered by the user.
        """
        search_by = self.search_var.get()
        query = self.genre_var.get() if search_by == "Genre" else self.query_entry.get().strip()
        self.result_tree.delete(*self.result_tree.get_children())  # Clear the TreeView

        if not query:
            messagebox.showerror("Search Error", "Please enter a value to search.")
            return
        try:
            results = None
            if search_by == "Title":
                results = self.current_user.show_books_by_title(query)
            elif search_by == "Author":
                results = self.current_user.show_books_by_author(query)
            elif search_by == "Genre":
                results = self.current_user.show_books_by_genre(query)
            elif search_by == "Year":
                results = self.current_user.show_books_by_year(query)
            elif search_by == "Copies":
                results = self.current_user.show_books_by_copies(query)

            # Explicitly check if results are empty
            if results.empty:
                messagebox.showinfo("No Results", "No books found matching your search criteria.")
                return

            # Populate TreeView with results
            for _, row in results.iterrows():
                self.result_tree.insert(
                    "", "end",
                    values=(
                        row["title"],
                        row["author"],
                        row["genre"],
                        row["year"],
                        row["copies"],
                        "Yes" if row["is_loaned"] else "No",
                        row['loaned_count'],
                        row["popularity"],
                        row["client_list"],
                        row["waiting_list"],
                    )
                )


        except ValueError as ve:
            self.logger.write_log("Search Books", f"Search failed: {ve}", "ERROR")
            messagebox.showerror("Search Error", str(ve))
        except Exception as e:
            self.logger.write_log("Search Books", f"Search failed: {e}", "ERROR")
            messagebox.showerror("Error", f"Search failed: {e}")

    # -------------------------------------------------------------------------
    # 5. Search and Utility
    # -------------------------------------------------------------------------

    def set_status_message(self, message):
        if not hasattr(self, "status_bar"):
            self.status_bar = tk.Label(self.root, text="", bd=1, relief=tk.SUNKEN, anchor="w")
            self.status_bar.pack(side=tk.BOTTOM, fill=tk.X)
        self.status_bar.config(text=message)

    def get_selected_book(self, tree):
        try:
            selected_item = tree.selection()
            if not selected_item:
                messagebox.showerror("Error", "No book selected.")
                return None
            book_data = tree.item(selected_item, "values")
            try:
                return Book(
                    title=book_data[0],
                    author=book_data[1],
                    genre=Genre(book_data[2]),
                    year=int(book_data[3]),
                    copies=int(book_data[4]),
                    is_loaned=book_data[5],
                    loaned_count=int(book_data[6]),
                    popularity=int(book_data[7]),
                )
            except (ValueError, IndexError, KeyError) as e:
                messagebox.showerror("Error", f"Invalid book data: {e}")
                return None
        except:
            self.logger.write_log("Error", "No book selected.")


    def prompt_for_client_details(self):
        dialog = tk.Toplevel(self.root)
        dialog.title("Client Details")
        dialog.geometry("300x150")

        tk.Label(dialog, text="Name:").grid(row=0, column=0, padx=10, pady=5)
        name_entry = tk.Entry(dialog)
        name_entry.grid(row=0, column=1, padx=10, pady=5)

        tk.Label(dialog, text="Phone:").grid(row=1, column=0, padx=10, pady=5)
        phone_entry = tk.Entry(dialog)
        phone_entry.grid(row=1, column=1, padx=10, pady=5)

        result = {"name":"" , "phone": ""}

        def on_ok():
            result["name"] = name_entry.get().strip()
            result["phone"] = phone_entry.get().strip()
            dialog.destroy()

        def on_cancel():
            dialog.destroy()

        tk.Button(dialog, text="OK", command=on_ok).grid(row=2, column=0, padx=10, pady=10)
        tk.Button(dialog, text="Cancel", command=on_cancel).grid(row=2, column=1, padx=10, pady=10)

        dialog.transient(self.root)
        dialog.grab_set()
        self.root.wait_window(dialog)

        return (result["name"], result["phone"]) if result["name"] and result["phone"] else None


    def set_status_message(self, message: str):
        self.status_bar.config(text=message)


    def validate_book_inputs(self, title, author, year, copies, genre):
        """
        Validates inputs for book-related operations.
        Raises ValueError if validation fails.
        """
        if not title.strip():
            raise ValueError("Title is required.")
        if not author.strip():
            raise ValueError("Author is required.")
        if not genre.strip():
            raise ValueError("Genre is required.")
        if not year.isnumeric():
            raise ValueError("Year must be an integer.")
        if not copies.isnumeric() or int(copies) <= 0:
            raise ValueError("Copies must be a positive integer.")



    # -------------------------------------------------------------------------
    # 6. Run Application
    # -------------------------------------------------------------------------
    def run(self):
        self.root.mainloop()



if __name__ == "__main__":

    gui = LibraryGUI()
    gui.run()
