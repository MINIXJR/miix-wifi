#!/bin/sh
# Usage: sudo ./install.sh          on the tablet: installs and starts the Wi-Fi watchdog
#        sudo ./install.sh remove   removes it
set -e
[ "$(id -u)" = 0 ] || { echo "run: sudo ./install.sh" >&2; exit 1; }
cd "$(dirname "$0")"
if [ "$1" = remove ]; then
	systemctl disable --now miix-wifi-guard
	rm -f /usr/local/bin/miix-wifi-guard /etc/systemd/system/miix-wifi-guard.service
	systemctl daemon-reload; exit
fi
command -v nmcli >/dev/null || { echo "needs NetworkManager: sudo apt install network-manager nm-tray" >&2; exit 1; }
install -m755 miix-wifi-guard /usr/local/bin/
install -m644 miix-wifi-guard.service /etc/systemd/system/
systemctl daemon-reload
systemctl enable miix-wifi-guard
systemctl restart miix-wifi-guard
! systemctl is-enabled -q connman 2>/dev/null || echo "ConnMan also controls the Wi-Fi. Switch it off: sudo systemctl disable --now connman connman-wait-online"
