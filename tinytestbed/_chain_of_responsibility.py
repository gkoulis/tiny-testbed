"""
Chain of Responsibility.

Author: Dimitris Gkoulis
Created at: Friday 07 March 2025
"""

__all__ = ["Handler"]

from abc import ABC, abstractmethod
from typing import Any, Dict, Tuple, Optional

from ._helpers import now


class Handler(ABC):
    def __init__(self, successor: "Handler" = None) -> None:
        self._successor: Optional["Handler"] = successor
        self._last_dt_start: int = 0
        self._last_dt_end: int = 0
        self._last_request: Any = None
        self._last_response: Any = None
        self._timestamps: Dict[str, Tuple[int, int]] = {}

    def set_successor(self, successor: "Handler") -> None:
        self._successor = successor

    def _forward(self, timestamps: Dict[str, Tuple[int, int]]) -> None:
        self._timestamps = {**timestamps}

    @abstractmethod
    def name(self) -> str: ...

    @abstractmethod
    def _handle(self, request: Any) -> Any: ...

    def handle(self, request: Any) -> Any:
        self._last_request = request
        self._last_dt_start = now()
        self._timestamps[self.name()] = (self._last_dt_start, 0)
        self._last_response = self._handle(request=self._last_request)
        self._last_dt_end = now()
        self._timestamps[self.name()] = (self._last_dt_start, self._last_dt_end)
        if self._successor is None:
            return self._last_response
        else:
            self._successor._forward(timestamps=self._timestamps)
            return self._successor.handle(request=self._last_response)
