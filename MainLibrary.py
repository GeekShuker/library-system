from LogManager.Logger import Logger
from LibraryGUI.LibraryGUI import LibraryGUI

if __name__ == "__main__":
    # Initialize Logger
    logger = Logger()
    try:
        # Launch the GUI
        gui = LibraryGUI()
        gui.run()

    except FileNotFoundError as fnf_error:
        logger.write_log("System", f"File not found: {fnf_error}", "ERROR")
    except Exception as e:
        logger.write_log("System", f"Critical failure: {e}", "ERROR")
