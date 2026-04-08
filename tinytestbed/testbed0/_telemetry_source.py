"""
Author: Dimitris Gkoulis
Created at: Friday 07 March 2025
"""

__all__ = ["run"]

import logging
import pprint
from dataclasses import dataclass, field
from typing import Any, Dict, List

from ._contants import (
    SOURCE_ID,
    DEVICE_ID,
    ROLE_TELEMETRY_SOURCE,
    RASPBERRY_PI_TELEMETRY_MESSAGE_TEMPLATE,
    SECONDS,
    SECONDS_NS,
    MISFIRE_GRACE_SECONDS,
    TelemetryMessageDestination,
)
from ._schema import serialize_telemetry_message, ensure_contexts_readings_representation
from .._chain_of_responsibility import Handler
from .._helpers import hard_exit
from .._helpers import uuid4, get_window_start_ns
from .._mqtt import instantiate_mqtt_context, initialize_mqtt_context, publish_to_mqtt_topic, destroy_mqtt_context
from .._scheduler import IBlockingScheduler
from .._sensor_manager import instantiate_sensor_manager, initialize_sensor_manager, read_sensors

_logger = logging.getLogger("tinytestbed.testbed0._telemetry_source")


@dataclass
class SharedObject:
    scheduled_timestamp: int = field(default=0)
    correlation_id: str = field(default=None)
    sensors_data: Dict = field(default=None)
    deserialized_payload: Dict[str, Any] = field(default=None)
    deserialized_properties: Dict[str, Any] = field(default=None)
    serialized_payload: bytes = field(default=None)


class Initiate(Handler):
    def __init__(self) -> None:
        super().__init__(successor=None)

    def name(self) -> str:
        return "initiate"

    def _handle(self, request) -> SharedObject:
        request: SharedObject = SharedObject()
        request.scheduled_timestamp = get_window_start_ns(timestamp_ns=self._timestamps["initiate"][0], window_ns=SECONDS_NS)
        request.correlation_id = uuid4()
        return request


class SenseAndMeasure(Handler):
    def __init__(self) -> None:
        super().__init__(successor=None)

    def name(self) -> str:
        return "sense_and_measure"

    def _handle(self, request: SharedObject) -> SharedObject:
        request.sensors_data = read_sensors(sensor_name_list=None)
        return request


class Transform(Handler):
    def __init__(self) -> None:
        super().__init__(successor=None)

    def name(self) -> str:
        return "transform"

    def _handle(self, request: SharedObject) -> SharedObject:
        request.deserialized_payload = {
            "correlation_id": request.correlation_id,
            "device_id": DEVICE_ID,
            "timestamp": self._timestamps["sense_and_measure"][0],
            "contexts": ensure_contexts_readings_representation(contexts=request.sensors_data),
            "timestamps": {
                "source.scheduled": request.scheduled_timestamp,
                "source.initiate": self._timestamps["initiate"][0],
                "source.sense_and_measure": self._timestamps["sense_and_measure"][0],
                "source.transform": self._timestamps["transform"][0],
            },
        }
        return request


class Serialize(Handler):
    def __init__(self) -> None:
        super().__init__(successor=None)

    def name(self) -> str:
        return "serialize"

    def _handle(self, request: SharedObject) -> SharedObject:
        request.serialized_payload = serialize_telemetry_message(data=request.deserialized_payload)
        return request


class Print(Handler):
    def __init__(self) -> None:
        super().__init__(successor=None)

    def name(self) -> str:
        return "print"

    def _handle(self, request: SharedObject) -> None:
        payload_obj_formatted = pprint.pformat(object=request.deserialized_payload, indent=2, sort_dicts=False)
        _logger.info(f"\n{payload_obj_formatted}\n")


class Publish(Handler):
    def __init__(self) -> None:
        super().__init__(successor=None)

    def name(self) -> str:
        return "publish"

    def _handle(self, request: SharedObject) -> SharedObject:
        request.deserialized_properties = {
            "source.serialize-timestamp": str(self._timestamps["serialize"][0]),
            "source.publish-timestamp": str(self._timestamps["publish"][0]),
        }
        topic: str = RASPBERRY_PI_TELEMETRY_MESSAGE_TEMPLATE.format_map({"source_id": SOURCE_ID})
        payload: bytes = request.serialized_payload
        properties: Dict[str, Any] = request.deserialized_properties
        publish_to_mqtt_topic(topic=topic, payload=payload, properties=properties)
        return request


class _ChainOfResponsibilityFacade:
    def __init__(self) -> None:
        pass

    # noinspection PyAttributeOutsideInit
    def initialize(self, telemetry_message_destination: TelemetryMessageDestination) -> None:
        self._telemetry_message_destination: TelemetryMessageDestination = telemetry_message_destination

        self._initiate: Initiate = Initiate()
        self._sense_and_measure: SenseAndMeasure = SenseAndMeasure()
        self._transform: Transform = Transform()
        self._serialize: Serialize = Serialize()
        if self._telemetry_message_destination == TelemetryMessageDestination.CONSOLE:
            self._print: Print = Print()
        elif self._telemetry_message_destination == TelemetryMessageDestination.MQTT:
            self._publish: Publish = Publish()
        else:
            raise ValueError(f"Invalid TelemetryMessageDestination: {self._telemetry_message_destination}")

        self._initiate.set_successor(successor=self._sense_and_measure)
        self._sense_and_measure.set_successor(successor=self._transform)
        if self._telemetry_message_destination == TelemetryMessageDestination.CONSOLE:
            self._transform.set_successor(successor=self._print)
        elif self._telemetry_message_destination == TelemetryMessageDestination.MQTT:
            self._transform.set_successor(successor=self._serialize)
            self._serialize.set_successor(successor=self._publish)
        else:
            raise ValueError(f"Invalid TelemetryMessageDestination: {self._telemetry_message_destination}")

    def process(self) -> None:
        self._initiate.handle(request=None)


_COR: _ChainOfResponsibilityFacade = _ChainOfResponsibilityFacade()


def _job():
    _COR.process()


class _BlockingScheduler(IBlockingScheduler):
    def _schedule(self):
        self.scheduler.add_job(
            _job,
            "cron",
            second=f"*/{SECONDS}",
            misfire_grace_time=MISFIRE_GRACE_SECONDS,
            coalesce=True,
            max_instances=1,
        )


def run(sensor_name_list: List[str], telemetry_message_destination: TelemetryMessageDestination) -> None:
    _logger.info(f"Starting Telemetry Source\n\tDevice ID={DEVICE_ID}\n\tsensor_name_list={sensor_name_list}")
    instantiate_sensor_manager()
    initialize_sensor_manager(sensor_name_list=sensor_name_list)

    _COR.initialize(telemetry_message_destination=telemetry_message_destination)

    if telemetry_message_destination == TelemetryMessageDestination.MQTT:
        instantiate_mqtt_context()
        mqtt_client_id: str = f"{DEVICE_ID}-{ROLE_TELEMETRY_SOURCE}"
        initialize_mqtt_context(client_id=mqtt_client_id)

    blocking_scheduler: _BlockingScheduler = _BlockingScheduler()
    blocking_scheduler.run()  # blocks.

    if telemetry_message_destination == TelemetryMessageDestination.MQTT:
        destroy_mqtt_context()

    hard_exit(seconds=30, report=True, daemon=True)
