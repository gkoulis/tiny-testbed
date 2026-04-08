"""
Author: Dimitris Gkoulis
Created at: Friday 07 March 2025
"""

import fire


# noinspection PyMethodMayBeStatic
class TinyTestbedCLI:
    def run_telemetry_source(self, telemetry_message_destination_string: str) -> None:
        from ._bootstrap import boostrap
        from ._logging import set_up_logging

        boostrap()
        set_up_logging(directory=None, suffix="-telemetry-source")

        from typing import List
        from .testbed0 import run_telemetry_source
        from .testbed0._contants import TelemetryMessageDestination
        from ._sensor_manager import instantiate_sensor_manager, initialize_sensor_manager, destroy_sensor_manager_context

        telemetry_message_destination: TelemetryMessageDestination = TelemetryMessageDestination[telemetry_message_destination_string]

        instantiate_sensor_manager()
        available_sensor_name_list: List[str] = initialize_sensor_manager(sensor_name_list=None, stop_on_failure=False)

        run_telemetry_source(sensor_name_list=available_sensor_name_list, telemetry_message_destination=telemetry_message_destination)

        destroy_sensor_manager_context()

    def run_telemetry_aggregator(self, telemetry_message_destination_string: str) -> None:
        from ._bootstrap import boostrap
        from ._logging import set_up_logging

        boostrap()
        set_up_logging(directory=None, suffix="-telemetry-aggregator")

        from .testbed0 import run_telemetry_aggregator
        from .testbed0._contants import TelemetryMessageDestination

        telemetry_message_destination: TelemetryMessageDestination = TelemetryMessageDestination[telemetry_message_destination_string]

        run_telemetry_aggregator(telemetry_message_destination=telemetry_message_destination)


def main() -> None:
    fire.Fire(TinyTestbedCLI)


if __name__ == "__main__":
    main()
