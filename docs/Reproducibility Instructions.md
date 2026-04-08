# Reproducibility Instructions

### Power Setup

- Connect the Shelly Plus Plug S V2 to a power outlet.
- Connect the Raspberry Pi power adapter to the Raspberry Pi.
- Plug the Raspberry Pi power adapter into the Shelly Plus Plug S V2.

### Shelly Configuration

- Follow the _Shelly Plus Plug S V2 Setup Guide_ to configure each device.
- Enable and start monitoring scripts; ensure they are set to run at system startup.
- Verify that each Shelly Plus Plug S V2 publishes data to the MQTT broker. (Use a LAN-connected device with MQTT tools for testing.)

### Raspberry Pi Configuration

- Follow the _Raspberry Pi Setup Guide_ to configure each unit.
- Follow the _Avahi Setup Guide_ to enable mDNS.
- Confirm each Raspberry Pi can ping the others by hostname.

### System Integration

- Power the Raspberry Pi units via the output of the respective Shelly Plus Plug S V2 devices.
- Transfer source code to each Raspberry Pi.
- Install all required dependencies and services. Verify proper operation.

### Initialization

- Reset energy counters on each Shelly Plus Plug S V2.
- Start all services on the Raspberry Pi units.

## Optional Steps

- Mesh VPN Setup: Set up a WireGuard-based VPN and local DNS resolution using dnsmasq as per the WireGuard and dnsmasq Mesh VPN Setup Guide.
- Time Synchronization: Configure one Raspberry Pi as a time server. Update Shelly Plus Plug S V2 devices to use the time server's local hostname.
