"""
Author: Dimitris Gkoulis
Created at: Friday 07 March 2025
"""

__all__ = [
    "BME280Sensor",
]

import logging
from typing import Any, Dict, Optional, Tuple

from bme280 import BME280
from smbus2 import SMBus

from .specification import ISensor

_logger = logging.getLogger("tinytestbed.sensors.BME280")


class BME280Sensor(ISensor):
    def __init__(self) -> None:
        super().__init__(name="BME280")

        self.bus_number: int = 1
        self.bus: SMBus | None = None
        self.bme280: BME280 | None = None

    def _test_support(self) -> bool:
        # noinspection PyBroadException
        try:
            temperature = self.bme280.get_temperature()
        except Exception:
            return False

        # noinspection PyBroadException
        try:
            humidity = self.bme280.get_humidity()
        except Exception:
            return False

        # noinspection PyBroadException
        try:
            pressure = self.bme280.get_pressure()
        except Exception:
            return False

        if temperature is None or humidity is None or pressure is None:
            return False

        if type(temperature) not in [float, int] or type(humidity) not in [float, int] or type(pressure) not in [float, int]:
            return False

        return True

    def initialize(self) -> Tuple[bool, Any]:
        # noinspection PyBroadException
        try:
            self.bus = SMBus(bus=self.bus_number)
            self.bme280 = BME280(i2c_dev=self.bus)
            return True, None
        except Exception as ex:
            self.bus = None
            self.bme280 = None
            del self.bus
            del self.bme280
            return False, ex

    def read(self) -> Optional[Dict]:
        temperature: float = self.bme280.get_temperature()  # Temperature: Degrees Celsius (°C)
        humidity: float = self.bme280.get_humidity()  # Humidity: Percentage (% relative humidity)
        pressure: float = self.bme280.get_pressure()  # Pressure: Hectopascals (hPa)

        return {
            "temperature": temperature,
            "humidity": humidity,
            "pressure": pressure,
        }

    def destroy(self) -> None:
        if self.bus is not None:
            self.bus.close()
        self.bus = None
        self.bme280 = None
