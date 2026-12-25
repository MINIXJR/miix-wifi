# miix-wifi-guard: keeps the Wi-Fi of the Lenovo Miix 300 connected

For a tablet that runs unattended, for example as a kiosk. Made for the Wi-Fi chip RTL8723BS (driver `r8723bs`) of the Lenovo Miix 300-10IBY on Debian 12 with NetworkManager.

It checks every minute and reconnects when

- the router does not answer, or
- broadcasts no longer arrive. The tablet looks connected then, but other devices cannot find it.

When reconnecting does not help, it restarts the network services.

## Install

Copy this folder to the tablet, open a terminal in it and run:

```bash
sudo ./install.sh
```

```bash
sudo miix-wifi-guard
```

Both lines have to begin with `ok`.

Two programs must not control the Wi-Fi at the same time. LXQt brings ConnMan along. With NetworkManager in use, switch it off:

```bash
sudo systemctl disable --now connman connman-wait-online
```

## Good to know

- What it did: `journalctl -u miix-wifi-guard`
- It does nothing while Wi-Fi is switched off in the desktop. A connection that is only disconnected comes back within about a minute.
- A router without IPv6 does not answer the broadcast question. The guard then checks the router only.
- Remove: `sudo ./install.sh remove`

## More for this tablet

- [lenovo-miix-300-linux](https://github.com/xpoback/lenovo-miix-300-linux): the guide, what works and what does not
- [miix-cameras](https://github.com/xpoback/miix-cameras): drivers for both cameras
- [miix-rotate](https://github.com/xpoback/miix-rotate): screen, touch and automatic rotation

MIT license, see `LICENSE`.
