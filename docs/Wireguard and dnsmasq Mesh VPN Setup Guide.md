# WireGuard + dnsmasq Mesh VPN Setup for Raspberry Pis

## Overview
Create a private VPN mesh between Raspberry Pis using WireGuard, with local DNS resolution via `dnsmasq`. This setup bypasses router isolation and provides secure, peer-to-peer communication.

---

## Network Plan
| Device   | Role        | LAN IP        | VPN IP      | Notes                       |
|----------|-------------|---------------|-------------|-----------------------------|
| RPi1     | VPN Server  | 192.168.2.16  | 10.10.0.1   | Runs WireGuard + dnsmasq    |
| RPi2     | VPN Client  | 192.168.2.17  | 10.10.0.2   | Connects to RPi1 VPN        |
| RPi3     | VPN Client  | 192.168.2.18  | 10.10.0.3   | Connects to RPi1 VPN        |

---

## 1. Install WireGuard and dnsmasq
Run this on **all RPIs**:

```bash
sudo apt update
sudo apt install wireguard
```

On **RPi1 only**:
```bash
sudo apt install dnsmasq
```

---

## 2. Generate WireGuard Keys
On **each RPi**:

```bash
umask 077
wg genkey | tee privatekey | wg pubkey > publickey
```

Save the keys. You'll need to exchange public keys between devices.

---

## 3. WireGuard Configs

### RPi1 (Server) - `/etc/wireguard/wg0.conf`
```ini
[Interface]
Address = 10.10.0.1/24
ListenPort = 51820
PrivateKey = <RPi1_private_key>
SaveConfig = true

[Peer]
PublicKey = <RPi2_public_key>
AllowedIPs = 10.10.0.2/32

[Peer]
PublicKey = <RPi3_public_key>
AllowedIPs = 10.10.0.3/32
```

### RPi2 - `/etc/wireguard/wg0.conf`
```ini
[Interface]
Address = 10.10.0.2/24
PrivateKey = <RPi2_private_key>
DNS = 10.10.0.1

[Peer]
PublicKey = <RPi1_public_key>
AllowedIPs = 10.10.0.0/24
Endpoint = 192.168.2.16:51820
PersistentKeepalive = 25
```

### RPi3 - `/etc/wireguard/wg0.conf`
Same as RPi2, but use `10.10.0.3/24` and RPi3 keys.

---

## 4. Start WireGuard
```bash
sudo wg-quick up wg0
sudo systemctl enable wg-quick@wg0
```

Use `sudo wg` to check tunnel status.

---

## 5. Enable IP Forwarding on RPi1
```bash
sudo nano /etc/sysctl.conf
```
Uncomment:
```ini
net.ipv4.ip_forward=1
```
Then:
```bash
sudo sysctl -p
```

---

## 6. Configure dnsmasq on RPi1
```bash
sudo nano /etc/dnsmasq.conf
```

Add:
```ini
interface=wg0
listen-address=10.10.0.1
local=/wg/
domain=wg
expand-hosts
bogus-priv
no-resolv

address=/raspberrypi1.wg/10.10.0.1
address=/raspberrypi2.wg/10.10.0.2
address=/raspberrypi3.wg/10.10.0.3
```

Then:
```bash
sudo systemctl restart dnsmasq
sudo systemctl enable dnsmasq
```

---

## 7. Use dnsmasq on RPi1

Ensure RPi1 uses its own dnsmasq:

```bash
sudo nano /etc/resolv.conf
```

Set:
```bash
nameserver 127.0.0.1
```

Or make it persistent:
```bash
sudo apt install resolvconf
sudo nano /etc/resolvconf/resolv.conf.d/head
```
Add:
```bash
nameserver 127.0.0.1
```

Then:
```bash
sudo resolvconf -u
```

---

## 8. Test Everything

From **any Pi**:
```bash
ping 10.10.0.1           # ping VPN gateway
ping raspberrypi2.wg     # test DNS
```

You now have a secure, encrypted, and DNS-resolved VPN mesh for your Raspberry Pi cluster. 🎉
