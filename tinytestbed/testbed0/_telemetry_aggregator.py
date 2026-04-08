"""
Author: Dimitris Gkoulis
Created at: Friday 07 March 2025
"""

__all__ = ["run"]

import copy
import json
import logging
import pprint
import time
from dataclasses import dataclass, field
from typing import Any, Dict

from paho.mqtt.client import Client, MQTTMessage

from ._contants import (
    DEVICE_ID,
    ROLE_TELEMETRY_AGGREGATOR,
    TELEMETRY_MESSAGE_TEMPLATE,
    is_raspberry_pi_topic,
    is_shelly_plus_plug_s_v2_topic,
    EXPORT_MINUTES,
    EXPORT_MINUTES_NS,
    EXPORT_MISFIRE_GRACE_SECONDS,
    TelemetryMessageDestination,
)
from ._schema import serialize_telemetry_message, deserialize_telemetry_message, ensure_contexts_readings_representation
from ._sqlite import instantiate_sqlite_context, initialize_sqlite_context, insert, export, cleanup, destroy_sqlite_context
from .._chain_of_responsibility import Handler
from .._helpers import get_window_start_ns, hard_exit
from .._mqtt import (
    instantiate_mqtt_context,
    initialize_mqtt_context,
    subscribe_to_mqtt_topic,
    unsubscribe_from_mqtt_topic,
    destroy_mqtt_context,
    extract_user_properties,
)
from .._scheduler import IBlockingScheduler

_logger = logging.getLogger("tinytestbed.testbed0._telemetry_aggregator")


@dataclass
class SharedObject:
    mqtt_message: MQTTMessage = field(default=None)
    deserialized_payload: Dict = field(default=None)
    deserialized_properties: Dict = field(default=None)
    telemetry_message: Dict = field(default=None)
    serialized_telemetry_message: bytes = field(default=None)


class Initiate(Handler):
    def __init__(self) -> None:
        super().__init__(successor=None)

    def name(self) -> str:
        return "initiate"

    def _handle(self, request: MQTTMessage) -> SharedObject:
        request_: SharedObject = SharedObject()
        request_.mqtt_message = request
        return request_


class Deserialize(Handler):
    def __init__(self) -> None:
        super().__init__(successor=None)

    def name(self) -> str:
        return "deserialize"

    def _handle(self, request: SharedObject) -> SharedObject:
        mqtt_message: MQTTMessage = request.mqtt_message
        topic: str = mqtt_message.topic
        serialized_payload: bytes = mqtt_message.payload

        if is_raspberry_pi_topic(topic=topic) is True:
            deserialized_payload: Dict = deserialize_telemetry_message(data=serialized_payload)

            deserialized_properties: Dict = extract_user_properties(mqtt_message=mqtt_message)
            for key, value in deserialized_properties.items():
                if "timestamp" in key:
                    deserialized_properties[key] = int(value)

        elif is_shelly_plus_plug_s_v2_topic(topic=topic) is True:
            if serialized_payload[-1:] in b"0123456789":
                TS_STR_LENGTH: int = 19  # for ns resolution
                serialize_timestamp, publish_timestamp = int(serialized_payload[-(TS_STR_LENGTH * 2) : -TS_STR_LENGTH]), int(
                    serialized_payload[-TS_STR_LENGTH:]
                )
                deserialized_payload: Dict = json.loads(serialized_payload[0 : -(TS_STR_LENGTH * 2)])

                deserialized_properties: Dict = {"serialize_timestamp": serialize_timestamp, "publish_timestamp": publish_timestamp}
            else:
                deserialized_payload: Dict = json.loads(serialized_payload)

                deserialized_properties: Dict = {}

        else:
            raise Exception(f"Invalid topic: {topic}")

        request.deserialized_payload = deserialized_payload
        request.deserialized_properties = deserialized_properties

        return request


class Transform(Handler):
    def __init__(self) -> None:
        super().__init__(successor=None)

    def name(self) -> str:
        return "transform"

    def _handle(self, request: SharedObject) -> SharedObject:
        deserialized_payload: Dict = request.deserialized_payload
        deserialized_properties: Dict = request.deserialized_properties

        telemetry_message: Dict = copy.deepcopy(deserialized_payload)

        # --------------------------------------------------

        # @future Only if required.
        telemetry_message["contexts"] = ensure_contexts_readings_representation(contexts=telemetry_message["contexts"])

        # --------------------------------------------------

        timestamps: Dict[str, int] = telemetry_message["timestamps"]

        if "source.serialize-timestamp" in deserialized_properties:
            timestamps["source.serialize"] = deserialized_properties["source.serialize-timestamp"]

        if "source.publish-timestamp" in deserialized_properties:
            timestamps["source.publish"] = deserialized_properties["source.publish-timestamp"]

        if "broker.ingress-timestamp" in deserialized_properties:
            timestamps["broker.ingress"] = deserialized_properties["broker.ingress-timestamp"]

        if "broker.egress-timestamp" in deserialized_properties:
            timestamps["broker.egress"] = deserialized_properties["broker.egress-timestamp"]

        # I don't think I need `aggregator.ingested`. But if I add queued-ops I will definitely need it.
        timestamps["aggregator.initiate"] = self._timestamps["initiate"][0]
        timestamps["aggregator.deserialize"] = self._timestamps["deserialize"][0]
        timestamps["aggregator.transform"] = self._timestamps["transform"][0]

        request.telemetry_message = telemetry_message

        return request


class Print(Handler):
    def __init__(self) -> None:
        super().__init__(successor=None)

    def name(self) -> str:
        return "print"

    def _handle(self, request: SharedObject) -> None:
        payload_obj_formatted = pprint.pformat(object=request.telemetry_message, indent=2, sort_dicts=False)
        _logger.info(f"\n{request.mqtt_message.topic}\n{payload_obj_formatted}\n\n")


class Serialize(Handler):
    def __init__(self) -> None:
        super().__init__(successor=None)

    def name(self) -> str:
        return "serialize"

    def _handle(self, request: SharedObject) -> SharedObject:
        request.serialized_telemetry_message = serialize_telemetry_message(data=request.telemetry_message)
        return request


class Persist(Handler):
    def __init__(self) -> None:
        super().__init__(successor=None)

    def name(self) -> str:
        return "persist"

    def _handle(self, request: SharedObject) -> None:
        timestamp: int = self._timestamps["initiate"][0]
        data: bytes = request.serialized_telemetry_message
        insert(timestamp=timestamp, data=data)


class _ChainOfResponsibilityFacade:
    def __init__(self) -> None:
        pass

    # noinspection PyAttributeOutsideInit
    def initialize(self, telemetry_message_destination: TelemetryMessageDestination) -> None:
        self._telemetry_message_destination: TelemetryMessageDestination = telemetry_message_destination

        self._initiate: Initiate = Initiate()
        self._deserialize: Deserialize = Deserialize()
        self._transform: Transform = Transform()
        if self._telemetry_message_destination == TelemetryMessageDestination.CONSOLE:
            self._print: Print = Print()
        elif self._telemetry_message_destination == TelemetryMessageDestination.PERSISTENCE:
            self._serialize: Serialize = Serialize()
            self._persist: Persist = Persist()
        else:
            raise ValueError(f"Invalid TelemetryMessageDestination: {self._telemetry_message_destination}")

        self._initiate.set_successor(successor=self._deserialize)
        self._deserialize.set_successor(successor=self._transform)

        if self._telemetry_message_destination == TelemetryMessageDestination.CONSOLE:
            self._transform.set_successor(successor=self._print)
        elif self._telemetry_message_destination == TelemetryMessageDestination.PERSISTENCE:
            self._transform.set_successor(successor=self._serialize)
            self._serialize.set_successor(successor=self._persist)
        else:
            raise ValueError(f"Invalid TelemetryMessageDestination: {self._telemetry_message_destination}")

    def process(self, mqtt_message: MQTTMessage) -> None:
        self._initiate.handle(request=mqtt_message)


_COR: _ChainOfResponsibilityFacade = _ChainOfResponsibilityFacade()


# noinspection PyUnusedLocal
def _callback(client: Client, userdata: Any, message: MQTTMessage) -> None:
    _COR.process(mqtt_message=message)


def _job():
    timestamp: int = time.time_ns()
    scheduled: int = get_window_start_ns(timestamp_ns=timestamp, window_ns=EXPORT_MINUTES_NS)
    t1: int = scheduled - EXPORT_MINUTES_NS  # inclusive
    t2: int = scheduled  # exclusive
    export(t1=t1, t2=t2)
    cleanup(t1=t1, t2=t2)


class _BlockingScheduler(IBlockingScheduler):
    def _schedule(self):
        minute: str = ",".join(str(m) for m in range(0, 60, EXPORT_MINUTES))
        self.scheduler.add_job(
            _job,
            "cron",
            minute=minute,
            second=0,
            misfire_grace_time=EXPORT_MISFIRE_GRACE_SECONDS,
            coalesce=True,
            max_instances=1,
        )


def run(telemetry_message_destination: TelemetryMessageDestination) -> None:
    _COR.initialize(telemetry_message_destination=telemetry_message_destination)

    instantiate_mqtt_context()
    mqtt_client_id: str = f"{DEVICE_ID}-{ROLE_TELEMETRY_AGGREGATOR}"
    initialize_mqtt_context(client_id=mqtt_client_id)

    instantiate_sqlite_context()
    initialize_sqlite_context()

    topic_filter: str = TELEMETRY_MESSAGE_TEMPLATE.format_map({"source_type": "+", "source_id": "+"})
    subscribe_to_mqtt_topic(topic_filter=topic_filter, func=_callback)

    blocking_scheduler: _BlockingScheduler = _BlockingScheduler()
    blocking_scheduler.run()  # blocks.

    unsubscribe_from_mqtt_topic(topic_filter=topic_filter)

    destroy_mqtt_context()
    destroy_sqlite_context()

    hard_exit(seconds=30, report=True, daemon=True)
