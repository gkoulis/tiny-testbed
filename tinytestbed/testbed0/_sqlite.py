"""
Author: Dimitris Gkoulis
Created at: Friday 07 March 2025
"""

__all__ = [
    "instantiate_sqlite_context",
    "initialize_sqlite_context",
    "insert",
    "export",
    "cleanup",
    "destroy_sqlite_context",
]

import datetime
import gzip
import logging
import os
import sqlite3
import struct
from typing import Optional

from ._contants import EMBEDDED_DATABASE_DIRECTORY, TELEMETRY_MESSAGE_EXPORT_DIRECTORY

_logger = logging.getLogger("tinytestbed._mqtt")


class _Context:
    def __init__(self) -> None:
        self.initialized: bool = False
        self.connection: Optional[sqlite3.Connection] = None


_C: Optional[_Context] = None


def instantiate_sqlite_context() -> None:
    global _C

    if _C is not None:
        _logger.debug("SQLite context is already instantiated.")
        return

    _C = _Context()


def initialize_sqlite_context() -> None:
    assert _C is not None, "SQLite context must be instantiated before initialization."

    if _C.initialized:
        _logger.info("SQLite context is already initialized. Skipping re-initialization.")
        return

    path_to_sqlite: str = os.path.join(EMBEDDED_DATABASE_DIRECTORY, "db.sqlite")
    _C.connection = sqlite3.connect(path_to_sqlite, isolation_level=None, check_same_thread=False)
    _C.connection.execute("PRAGMA journal_mode=WAL;")
    _C.connection.execute(
        "CREATE TABLE IF NOT EXISTS telemetry_message (id INTEGER PRIMARY KEY AUTOINCREMENT, timestamp INTEGER NOT NULL, data BLOB NOT NULL)"
    )
    _C.connection.execute("CREATE INDEX IF NOT EXISTS idx_telemetry_timestamp ON telemetry_message(timestamp);")

    _C.initialized = True
    _logger.debug("SQLite Context initialization complete.")


def insert(timestamp: int, data: bytes) -> None:
    _C.connection.execute("INSERT INTO telemetry_message (timestamp, data) VALUES (?, ?)", (timestamp, data))
    _C.connection.commit()


def export(t1: int, t2: int) -> None:
    dt1: datetime.datetime = datetime.datetime.fromtimestamp(t1 / 1e9, tz=datetime.timezone.utc)
    dt2: datetime.datetime = datetime.datetime.fromtimestamp(t2 / 1e9, tz=datetime.timezone.utc)

    dt1_str: str = dt1.strftime("%Y%m%d%H%M%S")
    dt2_str: str = dt2.strftime("%Y%m%d%H%M%S")

    file_name: str = f"TelemetryMessage-Raw-{dt1_str}-{dt2_str}.avro.gz"
    path_to_file: str = os.path.join(TELEMETRY_MESSAGE_EXPORT_DIRECTORY, file_name)

    with gzip.open(path_to_file, "wb") as out_file:
        cursor = _C.connection.execute("SELECT data FROM telemetry_message WHERE timestamp >= ? AND timestamp < ?", (t1, t2))
        count = 0
        for (data,) in cursor:
            out_file.write(struct.pack(">I", len(data)))
            out_file.write(data)
            count += 1

    _logger.info(f"Exported {count} TelemetryMessage instances ({dt1} - {dt2})")


def cleanup(t1: int, t2: int) -> None:
    _C.connection.execute("DELETE FROM telemetry_message WHERE timestamp >= ? AND timestamp < ?", (t1, t2))
    _C.connection.commit()


def destroy_sqlite_context() -> None:
    if _C is None:
        return

    if _C.initialized is False:
        return

    _C.connection.close()
    _C.connection = None
    _C.initialized = False
