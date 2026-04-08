"""
Author: Dimitris Gkoulis
Created at: Friday 07 March 2025
"""

__all__ = [
    "boostrap",
]

import configparser
import os


_boostrap: bool = False


def _is_raspberry_pi() -> bool:
    """Detect Raspberry Pi via /proc/cpuinfo."""
    try:
        with open("/proc/cpuinfo", "r") as f:
            return any("Raspberry Pi" in line for line in f)
    except FileNotFoundError:
        return False


def _get_serial_number__rpi() -> str:
    """Get Raspberry Pi serial number or fallback to a machine-specific constant."""
    serial = "0000000000000000"  # Default if not found.

    try:
        with open("/proc/cpuinfo", "r") as f:
            for line in f:
                if line.strip().startswith("Serial"):
                    serial = line.split(":")[1].strip()
                    break
    except FileNotFoundError:
        pass

    # If not a Raspberry Pi or no serial found, fallback to machine ID.
    if serial == "0000000000000000":
        try:
            if os.path.exists("/etc/machine-id"):
                with open("/etc/machine-id", "r") as f:
                    serial = f.read().strip()
            elif os.path.exists("/var/lib/dbus/machine-id"):
                with open("/var/lib/dbus/machine-id", "r") as f:
                    serial = f.read().strip()
        except Exception:
            pass  # Keep default if error occurs.

    return serial


_IS_RASPBERRY_PI: bool = _is_raspberry_pi()
_SERIAL_NUMBER: str = _get_serial_number__rpi()

_CURRENT_FILE = os.path.abspath(__file__)
_SOURCE_PATH: str = os.path.dirname(_CURRENT_FILE)
_PROJECT_PATH: str = os.path.dirname(_SOURCE_PATH)
_LOCAL_DATA_PATH: str = os.path.join(_PROJECT_PATH, "tinytestbed_localdata")
_CONFIGURATION_PATH: str = os.path.join(_LOCAL_DATA_PATH, "configuration")


def _load_configuration() -> None:
    directory: str = os.path.join(_LOCAL_DATA_PATH, "configuration")
    os.makedirs(directory, exist_ok=True)

    file_name: str = os.getenv("TINY_TESTBED_CONFIGURATION", "configuration.ini")
    path_to_file: str = os.path.join(directory, file_name)

    config_parser = configparser.ConfigParser()
    okay: bool = True if len(config_parser.read(path_to_file)) > 0 else False

    if okay is False:
        config_parser["mqtt"] = {
            "host": "localhost",
            "port": "1883",
            "keepalive": "60",
        }
        with open(path_to_file, "w") as out_file:
            config_parser.write(out_file)

    os.environ["MQTT_BROKER_HOST"] = config_parser.get("mqtt", "host", fallback="localhost")
    os.environ["MQTT_BROKER_PORT"] = config_parser.get("mqtt", "port", fallback="1883")
    os.environ["MQTT_BROKER_KEEPALIVE"] = config_parser.get("mqtt", "keepalive", fallback="60")


def boostrap() -> None:
    global _boostrap

    if _boostrap:
        raise RuntimeError("Boostrap has already been done. `boostrap()` can only be called once.")

    os.environ["IS_RASPBERRY_PI"] = str(_IS_RASPBERRY_PI)
    os.environ["SERIAL_NUMBER"] = _SERIAL_NUMBER

    os.environ["SOURCE_PATH"] = _SOURCE_PATH
    os.environ["PROJECT_PATH"] = _PROJECT_PATH
    os.environ["LOCAL_DATA_PATH"] = _LOCAL_DATA_PATH

    _load_configuration()

    _boostrap = True
