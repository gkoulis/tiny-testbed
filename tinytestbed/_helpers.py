"""
Author: Dimitris Gkoulis
Created at: Friday 07 March 2025
"""

__all__ = [
    "now",
    "uuid4",
    "get_window_start_ns",
    "hard_exit",
]

import logging
import os
import signal
import threading
import time
import uuid

_logger = logging.getLogger("tinytestbed._helpers")


def now() -> int:
    return time.time_ns()


def uuid4() -> str:
    return str(uuid.uuid4())


def get_window_start_ns(timestamp_ns: int, window_ns: int) -> int:
    return (timestamp_ns // window_ns) * window_ns


def hard_exit(seconds: int, report: bool, daemon: bool) -> None:

    def report_():
        for thread in threading.enumerate():
            _logger.warning(f"[THREAD] Thread is still active: Name: {thread.name}, ID: {thread.ident}, Daemon: {thread.daemon}")

    def kill_():
        logging.warning(f"[FATAL] Application still running after {seconds} seconds. Force killing now.")
        pid = os.getpid()
        os.kill(pid, signal.SIGKILL)  # 💀 Brutal, instant death (kills all threads, no cleanup)

    def safe_timer_(seconds_: int, func_) -> threading.Timer:
        thread_ = threading.Timer(seconds_, func_)
        thread_.name = f"hard_exit__safe_timer__{seconds_}__{func_.__name__}"
        thread_.daemon = daemon
        thread_.start()
        return thread_

    if report is True:
        safe_timer_(seconds_=int(seconds / 2), func_=report_)

    safe_timer_(seconds_=seconds, func_=kill_)
