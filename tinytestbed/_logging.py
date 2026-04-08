"""
Author: Dimitris Gkoulis
Created at: Friday 07 March 2025
"""

__all__ = ["set_up_logging"]

import copy
import logging
import logging.config
import os
from typing import Optional

_logging_configured = False
_LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "verbose": {
            "format": "{levelname} {asctime} {module} {process:d} {thread:d} {message}",
            "style": "{",
        },
        "simple": {
            "format": "{levelname} {asctime} {module} {message}",
            "style": "{",
        },
    },
    "handlers": {
        "console": {"class": "logging.StreamHandler", "formatter": "verbose"},
        "timed_rotating_file": {
            "class": "logging.handlers.TimedRotatingFileHandler",
            "filename": "app.log",
            "formatter": "verbose",
            "when": "midnight",
            "interval": 1,
        },
    },
    "loggers": {
        "root": {
            "level": "INFO",
            "handlers": ["console", "timed_rotating_file"],
        },
        "apscheduler": {"level": "WARNING"},
        "tinytestbed": {
            "level": "INFO",
        },
    },
}


def set_up_logging(directory: Optional[str] = None, suffix: str = "") -> None:
    global _logging_configured

    if _logging_configured:
        raise RuntimeError("Logging has already been configured. `set_up_logging()` can only be called once.")

    if directory is not None and suffix.strip() != "":
        raise RuntimeError("You cannot use both `directory` and `suffix`. Choose one.")

    if directory is None:
        directory = os.environ.get("LOCAL_DATA_PATH")
        if not directory:
            raise RuntimeError("LOCAL_DATA_PATH environment variable is not set and no directory was provided.")
        directory = os.path.join(directory, f"logs{suffix}")

    os.makedirs(directory, exist_ok=True)

    logging_config = copy.deepcopy(_LOGGING)
    logging_config["handlers"]["timed_rotating_file"]["filename"] = os.path.join(directory, "app.log")

    logging.config.dictConfig(logging_config)

    _logging_configured = True
