"""
Author: Dimitris Gkoulis
Created at: Friday 07 March 2025
"""

__all__ = [
    "RASPBERRY_PI_LITERAL",
    "SHELLY_PLUS_PLUG_S_V2_LITERAL",
    "SOURCE_TYPE",
    "SOURCE_ID",
    "DEVICE_ID",
    "ROLE_TELEMETRY_SOURCE",
    "ROLE_TELEMETRY_AGGREGATOR",
    "TELEMETRY_MESSAGE_TEMPLATE",
    "RASPBERRY_PI_TELEMETRY_MESSAGE_TEMPLATE",
    "SHELLY_PLUS_PLUG_S_V2_TELEMETRY_MESSAGE_TEMPLATE",
    "is_raspberry_pi_topic",
    "is_shelly_plus_plug_s_v2_topic",
    "SECONDS",
    "SECONDS_NS",
    "MISFIRE_GRACE_SECONDS",
    "EXPORT_MINUTES",
    "EXPORT_MINUTES_NS",
    "EXPORT_MISFIRE_GRACE_SECONDS",
    "TelemetryMessageDestination",
    "SOURCE_TELEMETRY_MESSAGE_DESTINATION",
    "AGGREGATOR_TELEMETRY_MESSAGE_DESTINATION",
    "EMBEDDED_DATABASE_DIRECTORY",
    "TELEMETRY_MESSAGE_EXPORT_DIRECTORY",
]

import enum
import os.path

from .._constants import LOCAL_DATA_PATH, SERIAL_NUMBER

RASPBERRY_PI_LITERAL: str = "RaspberryPi"
SHELLY_PLUS_PLUG_S_V2_LITERAL: str = "ShellyPlusPlugSV2"

SOURCE_TYPE: str = RASPBERRY_PI_LITERAL  # Currently, only RPI is supported (even if the software runs on PC for dev purposes).
SOURCE_ID: str = SERIAL_NUMBER
DEVICE_ID: str = f"{SOURCE_TYPE}-{SOURCE_ID}"

ROLE_TELEMETRY_SOURCE: str = "TelemetrySource"
ROLE_TELEMETRY_AGGREGATOR: str = "TelemetryAggregator"

TELEMETRY_MESSAGE_TEMPLATE: str = "testbed0/{source_type}/{source_id}/telemetry"
RASPBERRY_PI_TELEMETRY_MESSAGE_TEMPLATE: str = "testbed0/" + RASPBERRY_PI_LITERAL + "/{source_id}/telemetry"
SHELLY_PLUS_PLUG_S_V2_TELEMETRY_MESSAGE_TEMPLATE: str = "testbed0/" + SHELLY_PLUS_PLUG_S_V2_LITERAL + "/{source_id}/telemetry"


def is_raspberry_pi_topic(topic: str) -> bool:
    return topic.startswith("testbed0/RaspberryPi/")


def is_shelly_plus_plug_s_v2_topic(topic: str) -> bool:
    return topic.startswith("testbed0/ShellyPlusPlugSV2/")


SECONDS: int = 5
SECONDS_NS: int = SECONDS * 1_000_000_000
MISFIRE_GRACE_SECONDS: int = 2
assert MISFIRE_GRACE_SECONDS < SECONDS

EXPORT_MINUTES: int = 60
EXPORT_MINUTES_NS: int = EXPORT_MINUTES * 60 * 1_000_000_000
EXPORT_MISFIRE_GRACE_SECONDS = 60


class TelemetryMessageDestination(enum.Enum):
    CONSOLE = 1
    MQTT = 2
    PERSISTENCE = 3


SOURCE_TELEMETRY_MESSAGE_DESTINATION: TelemetryMessageDestination = TelemetryMessageDestination.MQTT
AGGREGATOR_TELEMETRY_MESSAGE_DESTINATION: TelemetryMessageDestination = TelemetryMessageDestination.PERSISTENCE


EMBEDDED_DATABASE_DIRECTORY: str = os.path.join(LOCAL_DATA_PATH, "db")
os.makedirs(EMBEDDED_DATABASE_DIRECTORY, exist_ok=True)


TELEMETRY_MESSAGE_EXPORT_DIRECTORY: str = os.path.join(LOCAL_DATA_PATH, "TelemetryMessage-Raw-Export")
os.makedirs(TELEMETRY_MESSAGE_EXPORT_DIRECTORY, exist_ok=True)
