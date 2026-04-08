# Shelly Plus Plug S V2 Setup Guide

## Initial Setup

### 1. Connect to Shelly Device
- Connect your device to the Wi-Fi network with a name (SSID) like:  
  `shelly1-84CCA87D7CDC`
- Open the Web Interface using the universal IP address:  
  `http://192.168.33.1`

### 2. Configure Wi-Fi Settings
- Navigate to Wi-Fi settings.
- Connect the device to your preferred network (Wi-Fi or SoftAP).
- Wait until it's connected – connection details will be shown below the "Wi-Fi 1 settings" and "MAC address" sections.
- Disable SoftAP.

### 3. Access Device Interface
- Open the following URL:  
  `http://ShellyPlusPlugS-C82E18080794`

### 4. Disable Unnecessary Services (for now)
- Disable the following:
  - **Bluetooth**
  - **Cloud**
  - **MQTT**
  - **WebSocket**
- Reboot the device.

### 5. Firmware Updates
- Navigate to:  
  `Settings > Firmware`  
  or: `http://shellyplusplugs-MAC/#/settings/firmware`
- Perform the first official update.
- Repeat the process until no further updates are available.
- Prefer **stable** builds over beta versions.

### 6. Set Device Information
- Go to: `Settings > Device Info`
- Set the device name to:  
  `ShellyPlusPlugSV2_X` *(replace X with a unique identifier)*
- Note: **Device ID** is the MAC address without colons (`:`) and is **read-only**.

### 7. Set Location and Time
- Navigate to: `Settings > Location and Time`
- Configure the **local SNTP server** if available.
- Set **Time Format** to **24 hours**.

## MQTT Configuration

### 8. Enable MQTT
- Go to MQTT via the icon at the top right.
- Enable **MQTT**.
- Leave other options disabled (unless explicitly required).

#### MQTT Settings
- **Prefix**:  
  `testbed0/ShellyPlusPlugSV2/MAC_ADDRESS/builtin`
- **Client ID**:  
  `ShellyPlusPlugSV2-MAC_ADDRESS`
- **Server**:  
  `IP:PORT` or `HOSTNAME:PORT`  
  e.g., `192.168.2.9:1883` or `broker.local:1883`
- Optionally, add **Username** and **Password** if your broker requires them.

- Reboot the device again.
- After reboot, the icon should display a Greek-like notification showing that the MQTT broker is live and active.

## Custom Script for Telemetry

### 9. Add Script
- Go to: `Scripts > Create Script`
- **Name**: `Telemetry Message`
- **Content**: Paste the contents from `scripting/ShellyPlusPlugSV2-TelemetryMessage-Script.js`
- Optionally, select **"Run on startup"**.
  - If not available in the editor, enable it later from the Scripts listing view.
- **Save and Start** the script.

## Final Step

### 10. Power On Target Device
- Go to the **Home** section.
- Click the **Power Button** to enable/power the designated device (e.g., the Raspberry Pi).
- **Keep the URL bookmarked** for quick access.

---

## Device URLs

- [1 - c82e18080794](http://shellyplusplugs-c82e18080794.local/#/)
- [2 - c82e1808c884](http://shellyplusplugs-c82e1808c884.local/#/)
- [3 - c82e180c46b8](http://shellyplusplugs-c82e180c46b8.local/#/)

---

## TODO: Device Mapping

| Device Name | MAC Address |
|-------------|-------------|
| RPI1        | MAC         |
| SHELLY1     | MAC         |
| ...         | ...         |
