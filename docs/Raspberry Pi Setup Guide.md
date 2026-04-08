# Raspberry Pi Setup Guide (WIP — not yet ready)

## Raspberry Pi Initial Setup Instructions

### 1. Flash Raspberry Pi OS

- Use **Raspberry Pi Imager**
- Choose OS: `Raspberry Pi OS Lite (32-bit)`
- In Advanced Settings (⚙️):
  - Enable **SSH**
  - Configure **WiFi**
  - Set **Hostname** (e.g., `tinytestbed-node1`)

### 2. Boot and Connect

- Boot the Pi
- Connect via SSH or monitor + keyboard

### 3. Run Configuration

Open the configuration tool:

```bash
sudo raspi-config
```

#### Recommended settings:

- **System Options → Boot / Auto Login**
  - Select: `Console` (instead of Desktop)
- **Localization**
  - Locale (e.g., `el_GR.UTF-8`)
  - Timezone
  - Keyboard layout
  - Wi-Fi country
- **Hostname**
  - Set to something like `tinytestbed-node1`
- **Filesystem**
  - Expand if needed
- **Timezone**
  - ```sudo timedatectl set-timezone Europe/Athens``` or use ```sudo raspi-config```
  - Verify the change ```timedatectl```

### 4. Reboot

```bash
sudo reboot
```

---

## 📦 Post-Boot Essentials _(to be added soon)_

- System updates
- Installing dependencies
- Cloning `tiny-testbed` repo
- Setting up testbed services (MQTT, logging, sensors)

> [TODO] Add full automation setup here later
