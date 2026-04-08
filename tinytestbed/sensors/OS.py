"""
Author: Dimitris Gkoulis
Created at: Friday 07 March 2025
"""

__all__ = [
    "get_boot_time",
    "get_uptime",
    "get_cpu_usage_per_core",
    "get_cpu_temperature",
    "get_cpu_temperature__rpi",
    "get_virtual_memory_usage",
    "get_swap_memory_usage",
    "get_disk_usage",
    "get_disk_io_counters",
    "get_network_io_counters",
    "OSSensor",
]

import logging
import time
from subprocess import PIPE, Popen
from typing import Any, Dict, List, Optional, Union, Tuple

import psutil

from .specification import ISensor
from .._constants import IS_RASPBERRY_PI

_logger = logging.getLogger("tinytestbed.sensors.OS")


def get_boot_time() -> float:
    return psutil.boot_time()


def get_uptime() -> float:
    return time.time() - get_boot_time()


def get_cpu_usage_per_core() -> Dict[str, float]:
    percentages: List[float] = psutil.cpu_percent(interval=None, percpu=True)
    return {f"cpu_usage_core{i + 1}": percentages[i] for i in range(0, len(percentages))}


def get_cpu_temperature() -> Optional[float]:
    """
    Get CPU temperature.
    Reads from thermal zone.
    If not available, returns None.
    """
    try:
        with open("/sys/class/thermal/thermal_zone0/temp", "r") as f:
            temp_milli = int(f.read().strip())
        return temp_milli / 1000.0  # Convert from millidegrees to Celsius
    except (FileNotFoundError, ValueError) as e:
        _logger.warning("Failed to read CPU temperature", exc_info=e)
        return None


if IS_RASPBERRY_PI is True:

    def get_cpu_temperature__rpi() -> Optional[float]:
        process = Popen(["vcgencmd", "measure_temp"], stdout=PIPE, universal_newlines=True)
        output, _error = process.communicate()
        return float(output[output.index("=") + 1 : output.rindex("'")])

else:

    def get_cpu_temperature__rpi() -> Optional[float]:
        return get_cpu_temperature()


def get_virtual_memory_usage() -> Dict[str, Union[float, int]]:
    """
    Get (virtual) memory usage snapshot.
    Includes total, used, available memory and usage percentage.
    """
    virtual_memory = psutil.virtual_memory()
    return {
        "total": virtual_memory.total,
        "used": virtual_memory.used,
        "available": virtual_memory.available,
        "percent": virtual_memory.percent,
    }


def get_swap_memory_usage() -> Dict[str, Union[float, int]]:
    """
    Get swap memory usage snapshot.
    """
    swap_memory = psutil.swap_memory()
    return {"total": swap_memory.total, "used": swap_memory.used, "free": swap_memory.free, "percent": swap_memory.percent}


def get_disk_usage() -> Dict[str, Union[float, int]]:
    """
    Get disk space usage snapshot for root partition.
    """
    disk_usage = psutil.disk_usage("/")
    return {"total": disk_usage.total, "used": disk_usage.used, "free": disk_usage.free, "percent": disk_usage.percent}


def get_disk_io_counters() -> Dict[str, int]:
    """
    Get disk I/O counters (total bytes read/written since boot).
    We compute rates manually by comparing snapshots over time.
    """
    disk_io_counters_ = psutil.disk_io_counters()
    return {
        "read_time": disk_io_counters_.read_time,
        "read_bytes": disk_io_counters_.read_bytes,
        "read_count": disk_io_counters_.read_count,
        "write_time": disk_io_counters_.write_time,
        "write_bytes": disk_io_counters_.write_bytes,
        "write_count": disk_io_counters_.write_count,
    }


def get_network_io_counters() -> Dict[str, int]:
    """
    Get network I/O counters (total bytes sent/received since boot).
    Rates are computed by comparing snapshots over time.
    """
    net_io_counters_ = psutil.net_io_counters()
    return {
        "bytes_recv": net_io_counters_.bytes_recv,
        "packets_recv": net_io_counters_.packets_recv,
        "bytes_sent": net_io_counters_.bytes_sent,
        "packets_sent": net_io_counters_.packets_sent,
        "errin": net_io_counters_.errin,
        "errout": net_io_counters_.errout,
        "dropin": net_io_counters_.dropin,
        "dropout": net_io_counters_.dropout,
    }


class OSSensor(ISensor):
    def __init__(self) -> None:
        super().__init__(name="OS")

    def _test_support(self) -> bool:
        return True

    def initialize(self) -> Tuple[bool, Any]:
        return True, None

    def read(self) -> Dict:
        return {
            "boot_time": get_boot_time(),
            "uptime": get_uptime(),
            **get_cpu_usage_per_core(),
            "cpu_temperature": get_cpu_temperature__rpi(),
            **{f"memory_{key}": value for key, value in get_virtual_memory_usage().items()},
            **{f"swap_{key}": value for key, value in get_swap_memory_usage().items()},
            **{f"disk_usage_{key}": value for key, value in get_disk_usage().items()},
            **{f"disk_io_counter_{key}": value for key, value in get_disk_io_counters().items()},
            **{f"network_io_counter_{key}": value for key, value in get_network_io_counters().items()},
        }

    def destroy(self) -> None:
        pass
