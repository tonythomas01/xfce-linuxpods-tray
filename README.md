# xfce-linuxpods-tray

A small GTK3 system tray indicator for the headless
[`linuxpods`](https://github.com/Explor3Universe/LinuxPods) AirPods daemon.
The installed command is `linuxpods-tray`.

LinuxPods ships its native GUI as a KDE Plasma 6 widget. On Xfce, MATE, i3,
Sway or any other desktop without KDE's Plasma widget, the daemon and CLI work
fine but there is no tray UI. `linuxpods-tray` fills that gap: it talks to the
same `io.github.Explor3Universe.LinuxPods.Manager` D-Bus service, so it works
with whatever AirPods model the daemon supports and does not touch Bluetooth
or the AirPods protocol itself.

![Screenshot of the tray menu](screenshot-menu.png)

## Features

- Tray icon showing connection state and active noise control mode
  (blue **N** = ANC, green **T** = Transparency, purple **A** = Adaptive,
  grey **O** = Off, slash = disconnected)
- Menu shows the device name/model, connection and in-ear state, and battery
  levels for left, right and case (or headphones on AirPods Max), including
  charging state
- Switch noise control between Off, Noise Cancellation, Transparency and
  Adaptive
- Toggle Conversational Awareness
- Reacts to daemon property-change signals (no polling); retries automatically
  if the daemon is still starting or restarts
- Left or right click opens the menu; autostarts on login

## Requirements

- `linuxpods` and its running user daemon (`linuxpods-daemon.service`)
- Python 3 with PyGObject (`python3-gobject`)
- GTK 3 (`gtk3`)
- libayatana-appindicator (`libayatana-appindicator-gtk3`)
- An Xfce panel with the Status Tray plugin (or any desktop with a
  StatusNotifierItem host)

On Fedora:

```bash
sudo dnf install linuxpods python3-gobject gtk3 libayatana-appindicator-gtk3
```

Pair and connect your AirPods as usual (Bluetooth settings or `bluetoothctl`);
LinuxPods does not pair them for you.

## Install

### From Copr (Fedora 44/45)

```bash
sudo dnf copr enable 01tonythomas/xfce-linuxpods-tray
sudo dnf install xfce-linuxpods-tray
```

### From source (current user)

For the current user (no root needed):

```bash
make install-user
```

This installs:

- `~/.local/bin/linuxpods-tray`
- `~/.local/share/applications/linuxpods-tray.desktop`
- `~/.config/autostart/linuxpods-tray.desktop`
- `~/.local/share/icons/hicolor/scalable/apps/linuxpods-tray-*.svg`

To start it immediately without logging out:

```bash
linuxpods-tray &
```

> **Xfce tip:** the panel caches icon themes. If the new tray icons do not show
> up after the first install, restart the panel once with `xfce4-panel -r` (or
> log out and back in).

System-wide:

```bash
sudo make install
```

(`make install` honours `PREFIX` and `DESTDIR`, so it can also be used for
packaging.)

To remove the user install:

```bash
make uninstall-user
```

### Manual install (without make)

```bash
install -Dm755 linuxpods_tray/tray.py ~/.local/bin/linuxpods-tray
install -Dm644 linuxpods-tray.desktop ~/.local/share/applications/linuxpods-tray.desktop
install -Dm644 linuxpods-tray.desktop ~/.config/autostart/linuxpods-tray.desktop
install -Dm644 icons/linuxpods-tray-*.svg ~/.local/share/icons/hicolor/scalable/apps/
```

## Usage

Click the tray icon (left or right) and pick a noise control mode or toggle
Conversational Awareness. `Quit` stops the tray; it starts again on next login.
The same actions remain available from the CLI if you prefer scripting:

```bash
linuxpods status
linuxpods noise:anc
linuxpods noise:transparency
linuxpods noise:off
linuxpods noise:adaptive
linuxpods ca:on
linuxpods ca:off
```

Run `linuxpods-tray --version` to print the version.

## How it works

`linuxpods-tray` is a thin D-Bus client for
`io.github.Explor3Universe.LinuxPods.Manager` on the session bus:

- `org.freedesktop.DBus.Properties.GetAll` — initial state
- `PropertiesChanged` signal — live battery, connection, mode and in-ear updates
- `SetNoiseControlMode(i)` — Off=0, Noise Cancellation=1, Transparency=2,
  Adaptive=3
- `SetConversationalAwareness(b)`
- `NameOwnerChanged` — detects daemon start/stop and reconnects

The tray icon is exported as a StatusNotifierItem through
`libayatana-appindicator3`, so it appears in the Xfce Status Tray plugin.
The app is single-instance (`Gtk.Application`).

Run the pure-Python unit tests with:

```bash
make test
```

## Status

Early-stage but functional. Tested on Fedora 45 (Xfce 4.20, X11) with
AirPods Pro (model A3063), LinuxPods 1.1.0 and PipeWire.

Current version: `0.1.0` — see [CHANGELOG.md](CHANGELOG.md) for what changed.

## Licence

MIT
