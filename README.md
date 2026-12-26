# miix-wifi-guard: keeps the Wi-Fi of the Lenovo Miix 300 connected

Wi-Fi watchdog for tablets that run unattended, for example as a kiosk. Developed for the Wi-Fi chip RTL8723BS (driver `r8723bs`) of the Lenovo Miix 300-10IBY on Debian 12 with NetworkManager.

It checks the connection every minute and reconnects when

- the router does not answer, or
- broadcasts no longer arrive. The tablet looks connected then, but other devices cannot find it.

When reconnecting does not help, it restarts the network services. After about five minutes offline, it also reloads the Wi-Fi driver, because `r8723bs` can get stuck and then refuses every connection (`Association request to the driver failed` in the log). Drivers of other Wi-Fi chips are left alone.

## Installation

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

## Notes

- Log: `journalctl -u miix-wifi-guard`
- It does nothing while Wi-Fi is switched off in the desktop. A connection that is only disconnected comes back within about a minute.
- A router without IPv6 does not answer the broadcast question. The guard then checks the router only.
- Removal: `sudo ./install.sh remove`

## Related projects

- [lenovo-miix-300-linux](https://github.com/xpoback/lenovo-miix-300-linux): the guide, what works and what does not
- [miix-cameras](https://github.com/xpoback/miix-cameras): drivers for both cameras
- [miix-rotate](https://github.com/xpoback/miix-rotate): screen, touch and automatic rotation

MIT license, see `LICENSE`.
