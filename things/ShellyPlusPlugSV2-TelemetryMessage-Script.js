/*
 * Shelly Docs:
 * - https://shelly-api-docs.shelly.cloud/gen2/ComponentsAndServices/Switch#status
 *
 * Author: Dimitris Gkoulis
 * Created at: Friday 11 April 2025
 */

const INTERVAL_SECS = 5;
const INTERVAL_MS = INTERVAL_SECS * 1000;
const INCLUDE_SERIALIZE_AND_PUBLISH_TIMESTAMP = true;

const sysInfo = Shelly.getComponentStatus("sys");
const SOURCE_TYPE = "ShellyPlusPlugSV2";
const SOURCE_ID = sysInfo.mac;
const DEVICE_ID = SOURCE_TYPE + "-" + SOURCE_ID;
const TOPIC = "testbed0/" + SOURCE_TYPE + "/" + SOURCE_ID + "/telemetry";

function now() {
  return Math.round(Date.now());
}

const SECS_TO_NS_MUL = 1_000_000_000;
const MS_TO_NS_MUL = 1_000_000;

function timestamp_to_higher_resolution(timestamp, multiplier) {
  return timestamp * multiplier;
}

function publishTelemetry() {
  // Initiate
  // --------------------------------------------------

  const initiate_ms = now();
  const initiate_timestamp = timestamp_to_higher_resolution(initiate_ms, MS_TO_NS_MUL);

  const scheduled_ms = Math.floor(initiate_ms / INTERVAL_MS) * INTERVAL_MS;
  const scheduled_timestamp = timestamp_to_higher_resolution(scheduled_ms, MS_TO_NS_MUL);

  // Sense / Measure
  // --------------------------------------------------

  const sense_measure_timestamp = timestamp_to_higher_resolution(now(), MS_TO_NS_MUL);
  const switch_status = Shelly.getComponentStatus("switch:0");
  // const sys_status = Shelly.getComponentStatus("sys");
  const uptime = Shelly.getUptimeMs();

  // Transform
  // @future takes some time. Laziness check!
  // --------------------------------------------------

  const transform_timestamp = timestamp_to_higher_resolution(now(), MS_TO_NS_MUL);
  const active_energy = switch_status.aenergy;
  const active_energy_min0_secs = active_energy.minute_ts;
  const active_energy_flat = {
    energy: active_energy.total, // watt-hours
    min0_energy: active_energy.by_minute[0], // Milliwatt-hours
    min0_timestamp: timestamp_to_higher_resolution(active_energy_min0_secs, SECS_TO_NS_MUL),
    min1_energy: active_energy.by_minute[1],
    min1_timestamp: timestamp_to_higher_resolution(active_energy_min0_secs - 60, SECS_TO_NS_MUL),
    min2_energy: active_energy.by_minute[2],
    min2_timestamp: timestamp_to_higher_resolution(active_energy_min0_secs - 120, SECS_TO_NS_MUL),
  };

  const payload = {
    correlation_id: "" + initiate_timestamp,
    device_id: DEVICE_ID,
    timestamp: sense_measure_timestamp,
    contexts: {
      power: {
        power: switch_status.apower, // watts
        voltage: switch_status.voltage, // volts
        current: switch_status.current, // amperes
      },
      energy: active_energy_flat,
      os: {
        uptime: uptime,
        temperature: switch_status.temperature.tC,
        disk_usage_total: sysInfo.fs_size,
        // disk_usage_used: sysInfo.X,
        disk_usage_free: sysInfo.fs_free,
        // disk_usage_percent: sysInfo.X,
        memory_total: sysInfo.ram_size,
        // memory_used: sysInfo.X,
        memory_free: sysInfo.ram_free,
        // memory_percent: sysInfo.X,
        memory_free_min: sysInfo.ram_min_free,
      }
    },
    timestamps: {
      "source.scheduled": scheduled_timestamp,
      "source.initiate": initiate_timestamp,
      "source.sense_and_measure": sense_measure_timestamp,
      "source.transform": transform_timestamp,
    }
  };

  // Serialize
  // --------------------------------------------------

  const serialize_timestamp = timestamp_to_higher_resolution(now(), MS_TO_NS_MUL);
  const serialized_payload = JSON.stringify(payload);

  // Publish
  // --------------------------------------------------

  const publish_timestamp = timestamp_to_higher_resolution(now(), MS_TO_NS_MUL);
  if (INCLUDE_SERIALIZE_AND_PUBLISH_TIMESTAMP) {
    // Ugly, but 'Properties' functionality is not supported.
    MQTT.publish(TOPIC, ((serialized_payload + serialize_timestamp) + publish_timestamp), 0, false);
  } else {
    MQTT.publish(TOPIC, serialized_payload, 0, false);
  }
}

function startPreciseTimer() {
  function scheduleNextTick() {
    const currentTimeMs = Date.now();
    const nextTickMs = Math.ceil(currentTimeMs / INTERVAL_MS) * INTERVAL_MS;
    let delayMs = nextTickMs - currentTimeMs;

    const MIN_DELAY_MS = 10;
    if (delayMs < MIN_DELAY_MS) {
      delayMs = INTERVAL_MS;
    }

    Timer.set(delayMs, false, function () {
      publishTelemetry();
      scheduleNextTick();
    });
  }

  scheduleNextTick();
}

startPreciseTimer();
