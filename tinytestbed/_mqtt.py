"""
Author: Dimitris Gkoulis
Created at: Friday 07 March 2025
"""

__all__ = [
    "instantiate_mqtt_context",
    "initialize_mqtt_context",
    "publish_to_mqtt_topic",
    "subscribe_to_mqtt_topic",
    "unsubscribe_from_mqtt_topic",
    "destroy_mqtt_context",
    "extract_user_properties",
]

import logging
from typing import Any, Callable, Dict, Optional, Union

import paho.mqtt.client as mqtt
from paho.mqtt.client import Properties, MQTTMessage, MQTTMessageInfo
from paho.mqtt.packettypes import PacketTypes

from ._constants import MQTT_BROKER_HOST, MQTT_BROKER_PORT, MQTT_BROKER_KEEPALIVE

_logger = logging.getLogger("tinytestbed._mqtt")


class _Context:
    def __init__(self) -> None:
        self.initialized: bool = False
        self.client: Optional[mqtt.Client] = None


_C: Optional[_Context] = None


def _on_message(client, userdata, message):
    print("inide")
    _logger.info(f"Received message ({len(message.payload)} bytes) on topic {message.topic}")


# noinspection PyUnusedLocal
def _on_connect(client, _userdata, flags_dict, reason, properties):
    if reason == 0:
        _logger.debug(f"Connected to MQTT broker!")
    else:
        _logger.error(f"Connection to MQTT broker failed with code {reason}")


def instantiate_mqtt_context() -> None:
    global _C

    if _C is not None:
        _logger.debug("MQTT context is already instantiated.")
        return

    _C = _Context()


def initialize_mqtt_context(client_id: str) -> None:
    assert _C is not None, "MQTT context must be instantiated before initialization."

    if _C.initialized:
        _logger.info("MQTT context is already initialized. Skipping re-initialization.")
        return

    # noinspection PyUnresolvedReferences
    callback_api_version: mqtt.CallbackAPIVersion = mqtt.CallbackAPIVersion.VERSION1
    # client_id: str =
    clean_session = None
    userdata = None
    # noinspection PyUnresolvedReferences
    protocol: mqtt.MQTTProtocolVersion = mqtt.MQTTProtocolVersion.MQTTv5
    transport: str = "tcp"
    reconnect_on_failure: bool = True
    manual_ack: bool = False

    # noinspection PyArgumentList
    _C.client = mqtt.Client(
        callback_api_version=callback_api_version,
        client_id=client_id,
        clean_session=clean_session,
        userdata=userdata,
        protocol=protocol,
        transport=transport,
        reconnect_on_failure=reconnect_on_failure,
        manual_ack=manual_ack,
    )
    _C.client.on_connect = _on_connect
    _C.client.on_message = _on_message

    try:
        _C.client.connect(host=MQTT_BROKER_HOST, port=MQTT_BROKER_PORT, keepalive=MQTT_BROKER_KEEPALIVE)
        _logger.debug(f"Connected to MQTT broker {MQTT_BROKER_HOST}:{MQTT_BROKER_PORT}.")
    except Exception as e:
        _logger.error(f"Failed to connect to MQTT broker {MQTT_BROKER_HOST}:{MQTT_BROKER_PORT}: {e}")
        return

    _C.client.loop_start()

    _C.initialized = True
    _logger.debug("MQTT Context initialization complete.")


def publish_to_mqtt_topic(
    topic: str, payload: Union[bytes, bytearray], qos: int = 0, retain: bool = False, properties: Optional[Dict[str, Any]] = None
) -> None:
    assert type(payload) == bytes or type(payload) == bytearray or type(payload) == str
    properties_ = None
    if properties is not None:
        properties_ = Properties(PacketTypes.PUBLISH)
        properties_.UserProperty = [(key_, value_) for key_, value_ in properties.items()]
    result: MQTTMessageInfo = _C.client.publish(topic=topic, payload=payload, qos=qos, retain=retain, properties=properties_)
    if result.rc != 0:
        _logger.warning(f"Failed to publish Message to topic {topic} with error code: {result.rc}")


def subscribe_to_mqtt_topic(topic_filter: str, func: Optional[Callable] = None) -> None:
    _C.client.subscribe(topic=topic_filter)
    if func is not None:
        _C.client.message_callback_add(sub=topic_filter, callback=func)


def unsubscribe_from_mqtt_topic(topic_filter: str) -> None:
    _C.client.unsubscribe(topic=topic_filter)
    _C.client.message_callback_remove(sub=topic_filter)


def destroy_mqtt_context() -> None:
    if _C is None:
        return

    if _C.initialized is False:
        return

    _C.client.loop_stop()

    _C.client.disconnect()
    _C.client = None
    _C.initialized = False


def extract_user_properties(mqtt_message: MQTTMessage) -> Dict[str, str]:
    # noinspection PyUnresolvedReferences
    property_list = mqtt_message.properties.UserProperty if mqtt_message.properties and mqtt_message.properties.UserProperty else []
    result: Dict[str, Any] = {}
    for key, value in property_list:
        if key in result:
            # If the key already exists, promote to list (to handle multiple values)
            if isinstance(result[key], list):
                result[key].append(value)
            else:
                result[key] = [result[key], value]
        else:
            result[key] = value
    return result
