"""
Author: Dimitris Gkoulis
Created at: Friday 07 March 2025
"""

__all__ = [
    "DHT22Sensor",
]

import logging
from typing import Any, Dict, Optional, Tuple

import adafruit_dht

from ._dht_constants import DHT22_PIN
from .specification import ISensor

_logger = logging.getLogger("tinytestbed.sensors.DHT22")


class DHT22Sensor(ISensor):
    def __init__(self) -> None:
        super().__init__(name="DHT22")

        self.dht22: adafruit_dht.DHT22 | None = None

    def _test_support(self) -> bool:
        # noinspection PyBroadException
        try:
            temperature = self.dht22.temperature
        except Exception:
            return False

        # noinspection PyBroadException
        try:
            humidity = self.dht22.humidity
        except Exception:
            return False

        if temperature is None or humidity is None:
            return False

        if type(temperature) not in [float, int] or type(humidity) not in [float, int]:
            return False

        return True

    def initialize(self) -> Tuple[bool, Any]:
        # noinspection PyBroadException
        try:
            self.dht22 = adafruit_dht.DHT22(DHT22_PIN)
            return True, None
        except Exception as ex:
            self.dht22 = None
            del self.dht22
            return False, ex

    def read(self) -> Optional[Dict]:
        try:
            temperature: float = self.dht22.temperature  # Temperature: Degrees Celsius (°C)
            humidity: float = self.dht22.humidity
        except RuntimeError as error:
            _logger.warning(f"Failed to read from {self._name}: {error} ({error.args[0]})")
            return None

        return {
            "temperature": temperature,
            "humidity": humidity,
        }

    def destroy(self) -> None:
        self.dht22 = None
