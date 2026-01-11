"""
Module for functions to set up logging.
For configuration yaml file is used.
"""

from os import PathLike
from pathlib import Path
from sys import stdout
from typing import List
from logging import StreamHandler, Logger, Filter, LogRecord, basicConfig, getLogger, DEBUG
from logging.config import dictConfig
from yaml import load as yload, SafeLoader


class LevelFilter(Filter):
    """Class for filtering logger's messages."""

    def __init__(self, levels: List):
        """
        Constructor for objects of class LevelFilter.
        Args:
            *levels(List): List with levels that will be ignored.
        """
        super().__init__()
        self.levels = levels

    def filter(self, record: LogRecord) -> bool:
        """
        Filtering logger's messages and passes only those, with levels not in the list that was passed during instance creation.
        Args:
            record(LogRecord): Logger's messages.
        Returns:
            bool: True, if message will pass. Otherwise, False.
        """

        return  record.levelname not in self.levels


def init_basic_logging() -> Logger:
    """
    Basic initialization of project's logger.
    Logs will be stored in the project's root in 'logging.csv' file if you do not change it.
    Args:

    Returns:
        Logger: Return logger instance.
    """
    console_handler: StreamHandler = StreamHandler(stdout)

    basicConfig(level = DEBUG,
                format = "%(asctime)s | %(name)s | %(funcName)s | [%(levelname)s] - %(message)s",
                datefmt = "%Y-%m-%d %H:%M:%S",
                handlers = [console_handler])

    logger: Logger = getLogger(__name__)
    logger.debug("Main logger initialized without configuration, just by using standard settings.")

    return logger


def setup_logging(config_path: str | PathLike[str]) -> Logger:
    """
    Creates and sets up the main logger of the project.
    Args:
        config_path(str | PathLike[str]): Path to the configuration file.
    Raises:
        RuntimeError: If config_path does not exist config file is not in yaml format.
    Returns:
          Logger: Return logger instance.
    """

    config_path: Path = Path(config_path)

    try:
        # Validating path
        if not config_path.exists() or config_path.suffix not in [".yaml", "yml"]:
            raise RuntimeError("Problem with configuration yaml file. It has to exist and be in 'yaml' or 'yml' formats.")

        # Reading yaml conf file
        with open(file=config_path, mode="r", encoding="utf-8") as file:
            config = yload(file, Loader=SafeLoader)

        dictConfig(config)

        logger: Logger = getLogger(__name__)
        logger.debug("Main logger initialized by using yaml configuration file.")

    except Exception as e:
        logger: Logger = init_basic_logging()
        logger.debug(f"Error acquired while initializing logger by yaml config: {type(e).__name__} | {e}")

    return logger


if __name__ == "__main__":
    pass