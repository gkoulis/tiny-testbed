"""
Author: Dimitris Gkoulis
Created at: Friday 07 March 2025
"""

__all__ = [
    "serialize_telemetry_message",
    "deserialize_telemetry_message",
    "ensure_contexts_readings_representation",
]

import io
import os
from pathlib import Path
from typing import Any, Dict, Union

import avro.schema
from avro.io import DatumWriter, DatumReader, BinaryEncoder, BinaryDecoder

_SCHEMA_PATH: str = os.path.join(Path(__file__).parent.resolve(), "telemetry-message.avsc")

SCHEMA = avro.schema.parse(open(_SCHEMA_PATH, "r").read())
WRITER = DatumWriter(SCHEMA)
READER = DatumReader(SCHEMA)

READING_VALUE_TYPE = Union[None, int, float, bool, str, bytes]


def serialize_telemetry_message(data: Dict) -> bytes:
    bytes_writer = io.BytesIO()
    encoder = BinaryEncoder(bytes_writer)
    WRITER.write(data, encoder)
    return bytes_writer.getvalue()


def deserialize_telemetry_message(data: bytes) -> Dict:
    bytes_reader = io.BytesIO(data)
    decoder = BinaryDecoder(bytes_reader)
    # noinspection PyTypeChecker
    return READER.read(decoder)


def _to_reading_value_union(val) -> Dict[str, READING_VALUE_TYPE]:
    if isinstance(val, bool):
        return {"boolean": val}

    elif isinstance(val, int):
        if -(2**31) <= val <= (2**31 - 1):
            return {"int": val}
        else:
            return {"long": val}

    elif isinstance(val, float):
        return {"double": val}

    elif isinstance(val, str):
        return {"string": val}

    elif isinstance(val, bytes):
        return {"bytes": val}

    elif val is None:
        return {"null": None}

    else:
        raise TypeError(f"Unsupported type: {type(val)} for value: {val}")


def _safe_str(value: Any) -> str:
    try:
        return str(value)
    except Exception:
        return "<unrepresentable>"


def _to_reading_value(val: Any) -> Dict[str, READING_VALUE_TYPE]:
    if isinstance(val, dict) and set(val.keys()) == {"value"}:
        value = val["value"]
    else:
        value = val

    if isinstance(value, (int, float, bool, str, bytes)) or value is None:
        return {"value": value}
    else:
        return {"value": _safe_str(value)}


def ensure_contexts_readings_representation(contexts: Dict) -> Dict:
    new_contexts: Dict[str, Dict[str, Dict[str, READING_VALUE_TYPE]]] = {}
    for context_name, context_data in contexts.items():
        new_contexts[context_name] = {}
        for reading_name, reading_value in context_data.items():
            new_contexts[context_name][reading_name] = _to_reading_value(val=reading_value)
    return new_contexts
