import logging
from pathlib import Path

#Define the log file name
LOG_FILE_NAME = 'trellix-api-logs.log'
LOG_DIR =Path(__file__).parent.parent.absolute()/'output'

if not LOG_DIR.exists():
    LOG_DIR.mkdir(exist_ok=True)

LOG_FILE_PATH = LOG_DIR / LOG_FILE_NAME

print(LOG_DIR)

def setup_logger(logger_name = 'trellix_api_logger', log_file = LOG_FILE_PATH, level = logging.INFO):

    """
    Configures and returns a logger.

    Args:
        logger_name (str): The name for the logger.
        log_file (str): The full path to the log file.
        level (int): The logging level (e.g., logging.INFO, logging.DEBUG).

    Returns:
        logging.Logger: The configured logger instance.
    """
    # Get the logger
    logger = logging.getLogger(logger_name)
    logger.setLevel(level) # Set the logging level

    # Prevent adding multiple handlers if logger is already configured
    if logger.hasHandlers():
        logger.handlers.clear()

    # Create a file handler to write logs to a file
    # 'a' mode appends to the file if it exists, creates it otherwise
    file_handler = logging.FileHandler(log_file, mode='a')

    # Create a formatter to define the log message format
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(module)s - %(levelname)s - %(funcName)s:%(lineno)d - %(message)s'
    )
    file_handler.setFormatter(formatter)

    # Add the file handler to the logger
    logger.addHandler(file_handler)

    # Optional: Add a stream handler to also print logs to the console
    # console_handler = logging.StreamHandler()
    # console_handler.setFormatter(formatter)
    # logger.addHandler(console_handler)

    return logger


# Create a default application logger instance
# Other modules can import this instance directly
app_logger = setup_logger()


app_logger.info("Hello logger")