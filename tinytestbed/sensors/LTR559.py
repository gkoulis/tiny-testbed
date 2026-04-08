"""
Author: Dimitris Gkoulis
Created at: Friday 07 March 2025
"""

__all__ = [
    "LTR559Sensor",
]

import logging
from typing import Any, Dict, Optional, Tuple

from ltr559 import LTR559

from .specification import ISensor

_logger = logging.getLogger("tinytestbed.sensors.LTR559")


class LTR559Sensor(ISensor):
    def __init__(self) -> None:
        super().__init__(name="LTR559")

        self.ltr559: LTR559 | None = None

    def _test_support(self) -> bool:
        # noinspection PyBroadException
        try:
            lux = self.ltr559.get_lux()
        except Exception:
            return False

        # noinspection PyBroadException
        try:
            proximity = self.ltr559.get_proximity()
        except Exception:
            return False

        if lux is None or proximity is None:
            return False

        if type(lux) not in [float, int] or type(proximity) not in [float, int]:
            return False

        return True

    def initialize(self) -> Tuple[bool, Any]:
        # noinspection PyBroadException
        try:
            self.ltr559 = LTR559()
            return True, None
        except Exception as ex:
            self.ltr559 = None
            del self.ltr559
            return False, ex

    def read(self) -> Optional[Dict]:
        """
        Lux: Lux (lx, a unit of illuminance)
        Proximity: Unitless (typically an arbitrary sensor value representing proximity, often higher values mean closer objects)
        """
        self.ltr559.update_sensor()  # @future Probably it is unnecessary. Ensure it.
        lux: float = self.ltr559.get_lux()
        proximity: int = self.ltr559.get_proximity()

        return {
            "lux": lux,
            "proximity": proximity,
        }

    def destroy(self) -> None:
        self.ltr559 = None
