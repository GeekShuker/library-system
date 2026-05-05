import pandas as pd
from werkzeug.security import generate_password_hash, check_password_hash

from exceptions import UserException


class User:
    USER_FILE = "UserManager/users.csv"
    HASH_METHOD = "pbkdf2:sha256"
    SALT_LENGTH = 16

    def __init__(self, username: str, plain_password: str):
        self.username = username
        self.hashed_password = self.create_hashed_password(plain_password)

    @staticmethod
    def create_hashed_password(password: str) -> str:
        """
        Hashes a plain-text password.
        """
        return generate_password_hash(password, method=User.HASH_METHOD, salt_length=User.SALT_LENGTH)

    @staticmethod
    def save_user(username: str, plain_password: str) -> bool:
        """
        Saves a new user with a hashed password to a CSV file.
        Returns True if the user was added successfully, False if the user already exists.
        Raises UserException on failure to access or write to the user file.
        """
        try:
            User._ensure_user_file()  # Ensure the user file is initialized
            users = pd.read_csv(User.USER_FILE)

            # Check if the username already exists
            if username in users["username"].values:
                return False  # Indicate the user already exists

            # Hash the password and add the new user
            hashed_password = User.create_hashed_password(plain_password)
            new_user = {"username": username, "password": hashed_password}
            users = pd.concat([users, pd.DataFrame([new_user])], ignore_index=True)

            # Save the DataFrame back to the CSV file
            users.to_csv(User.USER_FILE, index=False)
            return True  # Indicate success
        except FileNotFoundError:
            raise UserException("User data file not found.")
        except Exception as e:
            raise UserException(f"Failed to save user '{username}': {e}")

    @staticmethod
    def verify_user(username: str, plain_password: str) -> bool:
        """
        Verifies if a user exists and their password matches.
        """
        try:
            User._ensure_user_file()  # Ensure the user file is initialized
            users = pd.read_csv(User.USER_FILE)

            for _, user in users.iterrows():
                if str(user['username']) == str(username):
                    hashed_password = user['password']
                    if check_password_hash(hashed_password, plain_password):
                        return True
            return False
        except FileNotFoundError:
            raise UserException("User data file not found.")
        except Exception as e:
            raise UserException(f"An unexpected error occurred during user verification: {e}")


    @staticmethod
    def check_user(username: str, plain_password: str) -> bool:
        """
        Verifies if a user exists with the same name and password.
        """
        try:
            return User.verify_user(username, plain_password)
        except UserException as e:
            raise e  # Rethrow the same exception or handle it differently based on your application needs

    @staticmethod
    def _ensure_user_file():
        """
        Ensures the user file exists and contains the required columns.
        If the file is empty or missing, it initializes it with the appropriate structure.
        """
        required_columns = ["username", "password"]
        try:
            users = pd.read_csv(User.USER_FILE)
            # Add missing columns if they don't exist
            for column in required_columns:
                if column not in users.columns:
                    users[column] = ""  # Add missing columns with empty values
        except FileNotFoundError:
            # Create a new DataFrame if the file does not exist
            users = pd.DataFrame(columns=required_columns)
        except pd.errors.EmptyDataError:
            # Create a new DataFrame if the file is empty
            users = pd.DataFrame(columns=required_columns)

        # Save the corrected or initialized DataFrame back to the file
        users.to_csv(User.USER_FILE, index=False)
