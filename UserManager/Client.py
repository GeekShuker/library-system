import os
import pandas as pd
from LogManager.Logger import Logger
from NotificationManager.Observer import Observer


class Client(Observer):
    clients = []  #store all clients

    def __init__(self, name, phone):
        self.name = name
        self.phone = phone
        self.loaned_books = []  # List of Book titles
        self.waiting_list = []  # List of Book titles
        self.logger = Logger("UserManager/client_history")
        # Add the client to the global list if not already present
        if not any(c.name == self.name and c.phone == self.phone for c in Client.clients):
            Client.clients.append(self)
        self.ensure_csv_file_exists()

    @staticmethod
    def get_or_create_client(name, phone):
        """
        Get a client by name and phone. If the client does not exist, create a new one and save to CSV.
        """
        # Search in global clients
        for client in Client.clients:
            if client.name == name and client.phone == phone:
                return client

        # Create a new client if not found
        new_client = Client(name, phone)
        new_client.save_to_csv_c()
        return new_client

    @classmethod
    def get_all_clients_c(cls):
        """
        Load all clients from CSV and reconstruct their loaned books and waiting lists.
        """
        for client in Client.clients:
            client.save_to_csv_c()

        return cls.clients

    def ensure_csv_file_exists(self):
        """Ensure the CSV file exists and has the required columns."""

        filename = "UserManager/clients.csv"
        required_columns = ['name', 'phone', 'loaned_books', 'waiting_list']

        if os.path.exists(filename):
            try:
                df = pd.read_csv(filename)
                missing_columns = [col for col in required_columns if col not in df.columns]
                if missing_columns:
                    # Add missing columns and save the file
                    for col in missing_columns:
                        df[col] = ""
                    df.to_csv(filename, index=False)
            except pd.errors.EmptyDataError:
                # File exists but is empty, create it with the necessary columns
                df = pd.DataFrame(columns=required_columns)
                df.to_csv(filename, index=False)
        else:
            # File does not exist, create it with the necessary columns
            df = pd.DataFrame(columns=required_columns)
            df.to_csv(filename, index=False)

    def save_to_csv_c(self):
        """
        Save the client details to a CSV file. If the client exists, update their data.
        """
        filename = "UserManager/clients.csv"
        try:
            # Read the CSV file if it exists, otherwise initialize an empty DataFrame
            try:
                df = pd.read_csv(filename, dtype=str).fillna("")  # Ensure all data is read as strings
            except FileNotFoundError:
                df = pd.DataFrame(columns=["name", "phone", "loaned_books", "waiting_list"])

            # Check if the client already exists
            existing_client_index = df[(df["name"] == self.name) & (df["phone"] == self.phone)].index
            if not existing_client_index.empty:
                # Update the existing client's data
                df.loc[existing_client_index, "loaned_books"] = ",".join(str(book) for book in self.loaned_books)
                df.loc[existing_client_index, "waiting_list"] = ",".join(str(book) for book in self.waiting_list)
            else:
                # Add a new client if they don't exist
                new_client = pd.DataFrame([{
                    "name": self.name,
                    "phone": self.phone,
                    "loaned_books": ",".join(str(book) for book in self.loaned_books),
                    "waiting_list": ",".join(str(book) for book in self.waiting_list),
                }])
                df = pd.concat([df, new_client], ignore_index=True)

            # Save the updated DataFrame back to the CSV
            df.to_csv(filename, index=False)

        except Exception as e:
            raise e

    def update(self, subject, message):
        """
        Handles the notification from the Subject.
        """
        self.logger.write_log("",f"Dear {self.name}: {message}", "client history")


    def __str__(self):
        return f"{self.name},{self.phone}"

    def __eq__(self, other):
        return self.name == other.name and self.phone == other.phone




