# miix-wifi: Wi-Fi of the Lenovo Miix 300 on Debian 12

For the Wi-Fi chip RTL8723BS (driver `r8723bs`) of the Lenovo Miix 300-10IBY. Two independent parts:

- [`driver/`](#the-corrected-driver): the Wi-Fi driver of Debian's kernel 6.1 with a correction. Wi-Fi connects at the first attempt.
- [`miix-wifi-guard`](#the-watchdog): a watchdog that reconnects when the connection is lost, for tablets that run unattended, for example as a kiosk.

## The corrected driver

With the original driver, connecting can take up to two minutes after a start or after sleep. The log (`journalctl -u wpa_supplicant`) shows failed attempts, most of them after about 6 seconds:

```
CTRL-EVENT-ASSOC-REJECT status_code=1
```

**Cause:** Wi-Fi and Bluetooth share one antenna in this chip. Switching the chip on assigns the antenna to Bluetooth. The driver has to switch it to shared use before it connects, but skips this step when its remembered state says that it is already done. The chip then does not receive the router. A search always forces the switch, so the router still appears in the list of networks.

**Correction:** the switch is also forced before connecting. All changes to Debian's source are in [`driver/antenna-fix.patch`](driver/antenna-fix.patch).

| Lenovo Miix 300-10IBY, Debian 12, kernel 6.1.0-59 | Original driver | Corrected driver |
|---|---|---|
| Connecting after a restart, from the first attempt on | 8 to 129 seconds, 2 to 10 attempts (12 restarts) | 0.7 seconds, 1 attempt (1 restart) |
| Driver loaded anew, original and corrected behavior in turns | 12 seconds once, not within 45 seconds twice | 4, 4 and 9 seconds |
| Bluetooth packets lost while Wi-Fi connects | not measured | 0 of 719 |

Not tested: Bluetooth sound, waking from sleep, other devices with this chip.

The correction does not cover the second fault of this driver: broadcasts can stop arriving after the router changes its group key. The watchdog detects this and reconnects.

### Installing the driver

Building it on the tablet takes a few minutes per installed kernel.

```bash
sudo apt install dkms linux-headers-amd64
```

```bash
sudo ./driver/install.sh
```

The driver is built again after every update of the 6.1 kernel. `sudo ./driver/install.sh remove` goes back to the original.

## The watchdog

`miix-wifi-guard` needs NetworkManager. It checks the connection every minute and reconnects when

- the router does not answer, or
- broadcasts no longer arrive. The tablet looks connected then, but other devices cannot find it.

When reconnecting does not help, it restarts the network services. After about five minutes offline, it also reloads the Wi-Fi driver, because `r8723bs` can get stuck and then refuses every connection (`Association request to the driver failed` in the log). Drivers of other Wi-Fi chips are left alone.

### Installing the watchdog

Copy this folder to the tablet, open a terminal in it and run:

```bash
sudo ./install.sh
```

```bash
sudo miix-wifi-guard
```

Both lines should begin with `ok`.

Two programs must not control the Wi-Fi at the same time. LXQt brings ConnMan along. With NetworkManager in use, switch it off:

```bash
sudo systemctl disable --now connman connman-wait-online
```

### Notes

- Log: `journalctl -u miix-wifi-guard`
- It does nothing while Wi-Fi is switched off in the desktop. A connection that is only disconnected comes back within about a minute.
- A router without IPv6 does not answer the broadcast question. The guard then checks the router only.
- Removal: `sudo ./install.sh remove`

## Related projects

- [lenovo-miix-300-linux](https://github.com/xpoback/lenovo-miix-300-linux): the guide, what works and what does not
- [miix-cameras](https://github.com/xpoback/miix-cameras): drivers for both cameras
- [miix-rotate](https://github.com/xpoback/miix-rotate): screen, touch and automatic rotation

## License

Watchdog: MIT, see `LICENSE`. Driver: GPL-2.0, see `driver/LICENSE`. Its source is `drivers/staging/rtl8723bs` from Debian's package `linux-source-6.1`, version 6.1.195-1, by Realtek and the Linux developers.
