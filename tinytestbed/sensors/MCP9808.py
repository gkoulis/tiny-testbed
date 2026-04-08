"""
Author: Dimitris Gkoulis
Created at: Friday 07 March 2025
"""

__all__ = [
    "MCP9808Sensor",
]

import logging
from typing import Any, Dict, Tuple

import adafruit_mcp9808
import board
import busio

from .specification import ISensor

_logger = logging.getLogger("tinytestbed.sensors.MCP9808")


class MCP9808Sensor(ISensor):
    def __init__(self) -> None:
        super().__init__(name="MCP9808")

        self.i2c: busio.I2C | None = None
        self.mcp9808: adafruit_mcp9808.MCP9808 | None = None

    def _test_support(self) -> bool:
        # noinspection PyBroadException
        try:
            temperature = self.mcp9808.temperature
        except Exception:
            return False

        if temperature is None:
            return False

        if type(temperature) not in [float, int]:
            return False

        return True

    def initialize(self) -> Tuple[bool, Any]:
        # noinspection PyBroadException
        try:
            self.i2c = busio.I2C(board.SCL, board.SDA)
            self.mcp9808 = adafruit_mcp9808.MCP9808(self.i2c)
            return True, None
        except Exception as ex:
            self.i2c = None
            self.mcp9808 = None
            del self.i2c
            del self.mcp9808
            return False, ex

    def read(self) -> Dict:
        temperature: float = self.mcp9808.temperature  # Temperature: Degrees Celsius (°C)

        return {
            "temperature": temperature,
        }

    def destroy(self) -> None:
        self.i2c = None
        self.mcp9808 = None
