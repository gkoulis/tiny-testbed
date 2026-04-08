# Local NTP Server Setup Guide

### In all Raspberry Pi devices:

```shell
sudo apt update
sudo apt install chrony
```

### In Raspberry Pi 1 (server)

```shell
sudo nano /etc/chrony/chrony.conf
```

Set the public server:

```
# Uncomment the desired public server
# pool 2.debian.pool.ntp.org iburst
# server time.cloudflare.com iburst
# server time.google.com iburst

pool 2.debian.pool.ntp.org iburst
server time.cloudflare.com iburst
server time.google.com iburst
```

Add the following line at the end of file:

```
# allow 192.168.0.0/24
# allow 192.168.1.0/24
allow 192.168.2.0/24
```

### In Raspberry Pi 2 and Raspberry Pi 3 (clients) 

```shell
sudo nano /etc/chrony/chrony.conf
```

Add the following line after the commented line:

```
server raspberrypi1.local iburst prefer
# Uncomment to make hybrid.
# pool 2.debian.pool.ntp.org iburst
# server time.cloudflare.com iburst
# server time.google.com iburst

# OR

server 192.168.2.16 iburst prefer
# Uncomment to make hybrid.
# pool 2.debian.pool.ntp.org iburst
# server time.cloudflare.com iburst
# server time.google.com iburst
```

As you can see I use online too. And it's probably that chrony will use cloudflare's or google's.
If you want to solely rely on local time server set:

```
server raspberrypi1.local iburst

# OR

server 192.168.2.16 iburst
```

### In all Raspberry Pi devices

Restart Chrony

```shell
sudo systemctl restart chrony
```

### In Shelly Plus Plug S V2

Set `raspberrypi1.local` or `192.168.2.16` as SNTP server in Shelly Plus Plug S V2 (http://shellyplusplugs-MAC_ADDRESS.local/#/settings/location).

### Validate in server

```shell
chronyc tracking
chronyc sources -v
chronyc sourcestats
chronyc sourcestats -v
sudo chronyc clients
```

### Validate in clients

```shell
chronyc tracking
chronyc sources -v
chronyc sourcestats
chronyc sourcestats -v
```
