# Identifying Wi-Fi Client Isolation

Many consumer routers silently enable client isolation — a feature that prevents Wi-Fi devices from directly communicating with each other. This can block:

- ICMP (ping)
- ARP resolution
- mDNS and service discovery

## Symptoms of Client Isolation:

- Raspberry Pi 1 can ping the router (192.168.2.1), but **not** Raspberry Pi 2 or 3
- `.local` hostnames (mDNS) resolve but fail to ping
- `avahi-browse -at` shows Shelly devices but not other RPIs
- `ping raspberrypiX.local` results in `Destination Host Unreachable`

## How to Reproduce the Problem:

1. **Ensure All Devices Are on Wi-Fi**
   - Make sure all RPIs are connected via WLAN (not Ethernet).

2. **Try Direct Ping Between RPIs**
   ```bash
   ping 192.168.2.17  # from RPi3 to RPi2
   ```
   If you see:
   ```
   Destination Host Unreachable
   ```
   — it’s a sign of client isolation.

3. **Try mDNS Name Resolution**
   ```bash
   avahi-resolve-host-name raspberrypi2.local
   ping raspberrypi2.local
   ```
   If resolution works but ping fails, multicast is allowed but direct traffic is blocked.

4. **Check Visibility with Avahi**
   ```bash
   avahi-browse -at
   ```
   If you only see Shelly devices, but no RPIs listed as services or hosts, this confirms that Avahi announcements are not being shared peer-to-peer.

---

## Workaround: Use WireGuard + dnsmasq

The _Wireguard and dnsmasq Mesh VPN Setup Guide.md_ sets up a secure overlay network using WireGuard, with local DNS resolution managed by dnsmasq. This bypasses router-level isolation entirely.
