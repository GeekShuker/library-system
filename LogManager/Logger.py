class Logger:
    def __init__(self, log_file="library_log.txt"):
        self.log_file = log_file

    def write_log(self, action: str, message: str, level: str = "INFO"):
        log_line = f"[{level}] {action} - {message}\n"
        try:
            with open(self.log_file, "a", encoding="utf-8") as f:
                f.write(log_line)
        except Exception as e:
            print(f"Failed to write to log file: {e}")

    @staticmethod
    def log_action(action: str):
        """
        Decorator for logging actions based on exceptions and return values.
        """
        def decorator(func):
            def wrapper(*args, **kwargs):
                logger_instance = Logger()
                try:
                    result = func(*args, **kwargs)  # Execute the wrapped function
                    if result is False:
                        # Log as failure if the function returns False
                        logger_instance.write_log(action, "Failed", "ERROR")
                    else:
                        # Log as success otherwise
                        logger_instance.write_log(action, "Success", "INFO")
                    return result
                except Exception as e:
                    # Log the exception as a failure
                    logger_instance.write_log(action, f"Failed: {e}", "ERROR")
                    raise e  # Re-raise the exception

            return wrapper

        return decorator
