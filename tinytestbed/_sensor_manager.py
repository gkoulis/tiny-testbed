"""
Author: Dimitris Gkoulis
Created at: Friday 07 March 2025
"""

__all__ = [
    "instantiate_sensor_manager",
    "initialize_sensor_manager",
    "read_sensors",
    "destroy_sensor_manager_context",
]

import importlib
import logging
from typing import Dict, List, Optional

from .sensors.specification import ISensor

_logger = logging.getLogger("tinytestbed._sensor_manager")

_SENSOR_NAME_LIST: List[str] = [
    "BME280",
    "DHT11",
    "DHT22",
    "LTR559",
    "MCP9808",
    "OS",
]


class _Context:
    def __init__(self) -> None:
        self.sensor_dict: Dict[str, ISensor] = {}
        self.initialized: bool = False


_C: Optional[_Context] = None


def instantiate_sensor_manager() -> None:
    """Initialize the sensor manager context if it has not been instantiated yet."""
    global _C

    if _C is not None:
        _logger.debug("Sensor manager is already instantiated.")
        return

    _C = _Context()


def initialize_sensor_manager(sensor_name_list: Optional[List[str]] = None, stop_on_failure: bool = False) -> List[str]:
    assert _C is not None, "Sensor manager must be instantiated before initialization."

    if _C.initialized:
        _logger.info("Sensor manager is already initialized. Skipping re-initialization.")
        return []

    if sensor_name_list is None:
        sensor_name_list = _SENSOR_NAME_LIST

    sensor_name_list = list(set(sensor_name_list))
    available_sensor_name_list: List[str] = []

    for sensor_name in sensor_name_list:

        if sensor_name not in _SENSOR_NAME_LIST:
            _logger.warning(f"Skipping unknown sensor: {sensor_name}")
            continue

        # --------------------------------------------------

        package_root = __package__.split(".")[0] if __package__ else ""

        if package_root:
            module_path = f"{package_root}.sensors.{sensor_name}"
        else:
            module_path = f"sensors.{sensor_name}"  # Fallback if no package

        # --------------------------------------------------

        exception = None
        try:
            module = importlib.import_module(module_path)
        except ImportError as ex:
            exception = ex
        except Exception as ex:
            exception = ex

        if stop_on_failure is True and exception is not None:
            _logger.error(f"Failed to import {sensor_name}.", exc_info=exception)
            raise exception

        if exception is not None:
            continue  # unavailable. continue silently.

        # --------------------------------------------------

        exception = None
        try:
            # noinspection PyUnboundLocalVariable
            sensor_class = getattr(module, f"{sensor_name}Sensor")
            sensor_instance = sensor_class()
            initialized, exception_ = sensor_instance.initialize()
            if initialized is False and exception_ is None:
                raise RuntimeError(f"Failed to initialize sensor {sensor_name} (no details provided)")
            elif initialized is False and exception_ is not None:
                raise exception_
            _C.sensor_dict[sensor_name] = sensor_instance
        except AttributeError as ex:
            exception = ex
        except Exception as ex:
            exception = ex

        if stop_on_failure is True and exception is not None:
            _logger.error(f"Failed to initialize {sensor_name}.", exc_info=exception)
            raise exception

        if exception is not None:
            continue  # unavailable. continue silently.

        # --------------------------------------------------

        supported: bool = _C.sensor_dict[sensor_name].supported()
        if supported is False:
            del _C.sensor_dict[sensor_name]
            continue

        # --------------------------------------------------

        available_sensor_name_list.append(sensor_name)

    _C.initialized = True
    _logger.info(f"Sensor manager initialization complete. Available sensors: {available_sensor_name_list}")

    return available_sensor_name_list


def read_sensors(sensor_name_list: Optional[List[str]] = None) -> Dict:
    """Reads data from all initialized sensors or from a specified list.

    Args:
        sensor_name_list (Optional[List[str]]): List of sensors to read. If None, reads from all initialized sensors.

    Returns:
        Dict: Dictionary containing sensor readings.
    """
    assert _C is not None, "Sensor manager is not instantiated. Call `instantiate_sensor_manager()` first."
    assert _C.initialized, "Sensor manager is not initialized. Call `initialize_sensor_manager()` first."

    if sensor_name_list is None:
        sensor_name_list = list(_C.sensor_dict.keys())

    sensor_name_list = list(set(sensor_name_list))  # Remove duplicates

    data: Dict = {}

    for sensor_name in sensor_name_list:
        if sensor_name not in _C.sensor_dict:
            _logger.warning(f"Skipping {sensor_name}: Not found in initialized sensors.")
            continue

        try:
            data_ = _C.sensor_dict[sensor_name].read()
            if data_ is None:
                _logger.warning(f"Sensor {sensor_name} returned no data (None). Skipping entry.")
                continue
            data[sensor_name] = data_
        except Exception as e:
            _logger.error(f"Failed to read {sensor_name}: {e}")

    return data


def destroy_sensor_manager_context() -> None:
    assert _C is not None, "Sensor manager is not instantiated. Call `instantiate_sensor_manager()` first."
    assert _C.initialized, "Sensor manager is not initialized. Call `initialize_sensor_manager()` first."

    for sensor_name in _C.sensor_dict.keys():
        _C.sensor_dict[sensor_name].destroy()
