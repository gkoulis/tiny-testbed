"""
Author: Dimitris Gkoulis
Created at: Friday 07 March 2025
"""

__all__ = [
    "LOCAL_DATA_PATH",
    "SERIAL_NUMBER",
    "MQTT_BROKER_HOST",
    "MQTT_BROKER_PORT",
    "MQTT_BROKER_KEEPALIVE",
]

import os

LOCAL_DATA_PATH: str = os.environ["LOCAL_DATA_PATH"]

SERIAL_NUMBER: str = os.environ["SERIAL_NUMBER"]
IS_RASPBERRY_PI: bool = bool(os.environ["IS_RASPBERRY_PI"])

MQTT_BROKER_HOST: str = os.environ["MQTT_BROKER_HOST"]
MQTT_BROKER_PORT: int = int(os.environ["MQTT_BROKER_PORT"])
MQTT_BROKER_KEEPALIVE: int = int(os.environ["MQTT_BROKER_KEEPALIVE"])
