# TinyTestbed

TinyTestbed is a small telemetry testbed for Raspberry Pi based nodes.

It does two main jobs:

1. **Telemetry source**
   - Runs on a Raspberry Pi
   - Detects available sensors
   - Reads sensor and OS metrics every **5 seconds**
   - Builds a telemetry message
   - Sends it to MQTT, or prints it to the console for testing

2. **Telemetry aggregator**
   - Subscribes to telemetry topics on MQTT
   - Accepts messages from Raspberry Pi nodes and Shelly Plus Plug S V2 devices
   - Normalizes timestamps and reading formats
   - Stores messages in a local SQLite database
   - Exports raw telemetry in compressed `.avro.gz` files every **60 minutes**

## What it collects

Depending on the hardware available on a node, TinyTestbed can read:

- **BME280**: temperature, humidity, pressure
- **DHT11 / DHT22**: temperature, humidity
- **LTR559**: light and proximity
- **MCP9808**: temperature
- **OS metrics**: uptime, CPU load, CPU temperature, memory, swap, disk, and network stats

It skips sensors that are not installed or not supported on the current device.

## How it works

### Source side

The source process:

- boots the environment
- loads MQTT configuration from `tinytestbed_localdata/configuration`
- detects the device serial number
- initializes supported sensors
- schedules a reading every 5 seconds
- publishes Avro-encoded telemetry messages to MQTT topics like:

```text
testbed0/RaspberryPi/<source_id>/telemetry
```

### Aggregator side

The aggregator process:

- connects to the MQTT broker
- subscribes to:

```text
testbed0/+/+/telemetry
```

- deserializes incoming messages
- enriches them with timing metadata
- stores them in SQLite
- periodically exports and clears the processed time window

## Message format

Telemetry messages include:

- `correlation_id`
- `device_id`
- `timestamp`
- `contexts` containing sensor readings
- `timestamps` showing when each pipeline step happened

Messages are serialized with **Avro** using `telemetry-message.avsc`.

## Project structure

- `tinytestbed/main.py` - CLI entry point
- `tinytestbed/testbed0/_telemetry_source.py` - source pipeline
- `tinytestbed/testbed0/_telemetry_aggregator.py` - aggregator pipeline
- `tinytestbed/_sensor_manager.py` - sensor discovery and reading
- `tinytestbed/_mqtt.py` - MQTT helpers
- `tinytestbed/testbed0/_sqlite.py` - local persistence and export
- `tinytestbed/sensors/` - sensor implementations
- `docs/` - setup and reproducibility notes
- `automation/` - service and deployment helpers
- `things/` - Shelly device script

## Run

```bash
export TINY_TESTBED_CONFIGURATION=configuration.ini
python -m tinytestbed.main run_telemetry_source MQTT
python -m tinytestbed.main run_telemetry_aggregator PERSISTENCE
```

For local testing:

```bash
python -m tinytestbed.main run_telemetry_source CONSOLE
python -m tinytestbed.main run_telemetry_aggregator CONSOLE
```

## Local data

Runtime data is stored under:

```text
tinytestbed_localdata/
```

This includes:

- `configuration/` for MQTT settings
- `logs/` for rotating logs
- `db/` for SQLite storage
- `TelemetryMessage-Raw-Export/` for exported `.avro.gz` files
