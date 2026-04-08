"""
Author: Dimitris Gkoulis
Created at: Friday 07 March 2025
"""

__all__ = [
    "ISensor",
]

import logging
from abc import ABC, abstractmethod
from typing import Any, Dict, Tuple

_logger = logging.getLogger("tinytestbed.sensors._sensor")


class ISensor(ABC):
    def __init__(self, name: str):
        self._name: str = name
        self._supported: bool | None = None

    def name(self) -> str:
        return self._name

    @abstractmethod
    def _test_support(self) -> bool: ...

    def supported(self) -> bool:
        if self._supported is not None:
            return self._supported

        try:
            supported: bool = self._test_support()
            self._supported = supported
        except Exception:
            self._supported = False

        return self._supported

    @abstractmethod
    def initialize(self) -> Tuple[bool, Any]: ...

    @abstractmethod
    def read(self) -> Dict: ...

    @abstractmethod
    def destroy(self) -> None: ...
