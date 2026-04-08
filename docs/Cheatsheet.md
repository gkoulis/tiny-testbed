# Cheatsheet

Run:

```shell
export TINY_TESTBED_CONFIGURATION=configuration.ini
python -m tinytestbed.main run_telemetry_source MQTT|CONSOLE
python -m tinytestbed.main run_telemetry_aggregator CONSOLE|PERSISTENCE
```

Transfer code to Raspberry Pi:

```
rsync -avz --exclude=".idea" --exclude="__pycache__" --exclude="venv" /home/dgk/projects/prllxs_rpi_en0 wolfie@raspberrypi1.local:/home/wolfie/Desktop/PRLLXS0-0/
rsync -avz --exclude=".idea" --exclude="__pycache__" --exclude="venv" /home/dgk/projects/prllxs_rpi_en0 wolfie@raspberrypi2.local:/home/wolfie/Desktop/PRLLXS0-0/
rsync -avz --exclude=".idea" --exclude="__pycache__" --exclude="venv" /home/dgk/projects/prllxs_rpi_en0 wolfie@raspberrypi3.local:/home/wolfie/Desktop/PRLLXS0-0/
```

Code formatting:

```shell
python -m black prllxs_rpi_en0/
```

Shutdown a Raspberry Pi:

```shell
sudo shutdown -h now
```

Network stuff:

```shell
hostname -I
sudo lsof -i :1883
ip addr show
journalctl -u mosquitto-custom.service -b --no-pager -n 50
```
