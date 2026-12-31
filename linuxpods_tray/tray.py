#!/usr/bin/env python3
"""linuxpods-tray - system tray indicator for the LinuxPods AirPods daemon.

A small GTK3/StatusNotifierItem frontend for the headless `linuxpods-daemon`
D-Bus service.  It shows AirPods battery state and lets you switch noise
control modes (ANC / Transparency / Adaptive / Off) and Conversational
Awareness from the tray, which is handy on desktops without the KDE Plasma
widget (Xfce, MATE, Sway, i3, ...).
"""

import argparse
import sys

import gi

gi.require_version("Gtk", "3.0")
gi.require_version("AyatanaAppIndicator3", "0.1")

from gi.repository import AyatanaAppIndicator3, Gio, GLib, GObject, Gtk

BUS_NAME = "io.github.Explor3Universe.LinuxPods"
OBJECT_PATH = "/io/github/Explor3Universe/LinuxPods"
IFACE = "io.github.Explor3Universe.LinuxPods.Manager"

APP_ID = "io.github.tonythomas01.XfceLinuxpodsTray"
APP_TITLE = "LinuxPods Tray"
__version__ = "0.1.0"

# NoiseControlMode values from the LinuxPods daemon (enums.h).
NOISE_MODES = (
    (0, "Off", "off"),
    (1, "Noise Cancellation", "anc"),
    (2, "Transparency", "transparency"),
    (3, "Adaptive", "adaptive"),
)

NOISE_MODE_NAMES = {mode: name for mode, name, _ in NOISE_MODES}
NOISE_MODE_ICONS = {mode: f"linuxpods-tray-{slug}" for mode, _, slug in NOISE_MODES}
ICON_DISCONNECTED = "linuxpods-tray-disconnected"
ICON_FALLBACK = "audio-headphones"


def ear_text(props):
    """Return a short in-ear summary for the connected AirPods."""
    if not props.get("Connected"):
        return ""
    if props.get("HeadsetBatteryAvailable"):
        # AirPods Max have no in-ear sensors.
        return ""
    left = bool(props.get("LeftPodInEar"))
    right = bool(props.get("RightPodInEar"))
    left_case = bool(props.get("LeftPodInCase"))
    right_case = bool(props.get("RightPodInCase"))
    if left and right:
        return "both in ear"
    if left:
        return "left in ear"
    if right:
        return "right in ear"
    if left_case and right_case:
        return "in case"
    if left or right:
        return "one in ear"
    return "not in ear"


def battery_parts(props):
    """Return a list of (label, level_or_None, charging) battery entries."""
    if props.get("HeadsetBatteryAvailable"):
        return [(
            "Headphones",
            props.get("HeadsetBatteryLevel", 0),
            bool(props.get("HeadsetBatteryCharging")),
        )]
    available = any(
        props.get(f"{prefix}BatteryAvailable") for prefix in ("Left", "Right", "Case")
    )
    if not available:
        return []
    parts = []
    for label, prefix in (("Left", "Left"), ("Right", "Right"), ("Case", "Case")):
        if props.get(f"{prefix}BatteryAvailable"):
            parts.append((
                label,
                props.get(f"{prefix}BatteryLevel", 0),
                bool(props.get(f"{prefix}BatteryCharging")),
            ))
        else:
            parts.append((label, None, False))
    return parts


def battery_text(props):
    """Format the battery entries as a single menu line."""
    parts = battery_parts(props)
    if not parts:
        return "Battery: —"
    chunks = []
    for label, level, charging in parts:
        if level is None:
            chunks.append(f"{label} —")
            continue
        chunk = f"{label} {level}%"
        if charging:
            chunk += " (charging)"
        chunks.append(chunk)
    return "Battery: " + " · ".join(chunks)


def lowest_battery(props):
    """Return the lowest available battery percentage, or None."""
    levels = [level for _, level, _ in battery_parts(props) if level is not None]
    return min(levels) if levels else None


def status_text(props, daemon_available):
    """Return the connection state line shown in the menu."""
    if not daemon_available:
        return "LinuxPods daemon unavailable"
    if not props.get("Connected"):
        return "Disconnected"
    ear = ear_text(props)
    return "Connected" + (f" · {ear}" if ear else "")


def device_title(props):
    name = props.get("DeviceName") or "AirPods"
    model = props.get("DeviceModel") or ""
    return f"{name} ({model})" if model else name


class LinuxPodsClient(GObject.GObject):
    """Thin D-Bus client for io.github.Explor3Universe.LinuxPods.Manager."""

    __gsignals__ = {
        "changed": (GObject.SignalFlags.RUN_FIRST, None, ()),
    }

    def __init__(self):
        super().__init__()
        self.bus = Gio.bus_get_sync(Gio.BusType.SESSION, None)
        self.props = {}
        self.owner = None
        self._subscriptions = [
            self.bus.signal_subscribe(
                BUS_NAME,
                "org.freedesktop.DBus.Properties",
                "PropertiesChanged",
                OBJECT_PATH,
                None,
                Gio.DBusSignalFlags.NONE,
                self._on_properties_changed,
            ),
            self.bus.signal_subscribe(
                "org.freedesktop.DBus",
                "org.freedesktop.DBus",
                "NameOwnerChanged",
                "/org/freedesktop/DBus",
                BUS_NAME,
                Gio.DBusSignalFlags.NONE,
                self._on_name_owner_changed,
            ),
        ]
        self.refresh()

    def _on_name_owner_changed(self, _conn, _sender, _path, _iface, _signal, params):
        _name, _old_owner, new_owner = params.unpack()
        self.owner = new_owner or None
        if new_owner:
            self.refresh()
        else:
            self.props = {}
            self.emit("changed")

    def _on_properties_changed(self, _conn, sender, _path, _iface, _signal, params):
        iface_name, changed, invalidated = params.unpack()
        if iface_name != IFACE:
            return
        for key in invalidated:
            self.props.pop(key, None)
        self.props.update(changed)
        self.owner = sender
        self.emit("changed")

    def refresh(self):
        """Fetch all manager properties; called on start, retry and reconnect."""
        try:
            reply = self.bus.call_sync(
                BUS_NAME,
                OBJECT_PATH,
                "org.freedesktop.DBus.Properties",
                "GetAll",
                GLib.Variant("(s)", (IFACE,)),
                GLib.VariantType("(a{sv})"),
                Gio.DBusCallFlags.NONE,
                3000,
                None,
            )
            self.props = reply.unpack()[0]
            owner_reply = self.bus.call_sync(
                "org.freedesktop.DBus",
                "/org/freedesktop/DBus",
                "org.freedesktop.DBus",
                "GetNameOwner",
                GLib.Variant("(s)", (BUS_NAME,)),
                GLib.VariantType("(s)"),
                Gio.DBusCallFlags.NONE,
                1000,
                None,
            )
            self.owner = owner_reply.unpack()[0]
        except GLib.Error:
            self.props = {}
            self.owner = None
        self.emit("changed")

    def _call(self, method, params):
        try:
            self.bus.call_sync(
                BUS_NAME,
                OBJECT_PATH,
                IFACE,
                method,
                params,
                None,
                Gio.DBusCallFlags.NONE,
                3000,
                None,
            )
            return True
        except GLib.Error as exc:
            print(f"linuxpods-tray: {method} failed: {exc.message}", file=sys.stderr)
            return False

    def set_noise_mode(self, mode):
        if not self._call("SetNoiseControlMode", GLib.Variant("(i)", (mode,))):
            return False
        self.props["NoiseControlMode"] = mode
        self.emit("changed")
        return True

    def set_conversational_awareness(self, enabled):
        if not self._call("SetConversationalAwareness", GLib.Variant("(b)", (enabled,))):
            return False
        self.props["ConversationalAwareness"] = bool(enabled)
        self.emit("changed")
        return True


class TrayApp(Gtk.Application):
    def __init__(self):
        super().__init__(application_id=APP_ID, flags=Gio.ApplicationFlags.FLAGS_NONE)
        self.indicator = None
        self.client = None
        self.menu = None
        self._updating = False

    def do_activate(self):
        if self.indicator is not None:
            self._refresh_ui()
            return
        self.hold()
        self.client = LinuxPodsClient()
        self.client.connect("changed", self._on_changed)
        self._build_menu()
        self.indicator = AyatanaAppIndicator3.Indicator.new(
            "linuxpods-tray",
            ICON_DISCONNECTED,
            AyatanaAppIndicator3.IndicatorCategory.HARDWARE,
        )
        self.indicator.set_status(AyatanaAppIndicator3.IndicatorStatus.ACTIVE)
        self.indicator.set_title(APP_TITLE)
        self.indicator.set_menu(self.menu)
        self._refresh_ui()
        GLib.timeout_add_seconds(5, self._retry_refresh)

    def _build_menu(self):
        self.menu = Gtk.Menu()

        self.item_title = Gtk.MenuItem(label="AirPods")
        self.item_title.set_sensitive(False)
        self.menu.append(self.item_title)

        self.item_status = Gtk.MenuItem(label="")
        self.item_status.set_sensitive(False)
        self.menu.append(self.item_status)

        self.item_battery = Gtk.MenuItem(label="")
        self.item_battery.set_sensitive(False)
        self.menu.append(self.item_battery)

        self.menu.append(Gtk.SeparatorMenuItem())

        self.mode_items = {}
        first = None
        for mode, name, _slug in NOISE_MODES:
            if first is None:
                item = Gtk.RadioMenuItem(label=name)
                first = item
            else:
                item = Gtk.RadioMenuItem.new_with_label_from_widget(first, name)
            item.connect("toggled", self._on_mode_toggled, mode)
            self.menu.append(item)
            self.mode_items[mode] = item

        self.menu.append(Gtk.SeparatorMenuItem())

        self.item_ca = Gtk.CheckMenuItem(label="Conversational Awareness")
        self.item_ca.connect("toggled", self._on_ca_toggled)
        self.menu.append(self.item_ca)

        self.menu.append(Gtk.SeparatorMenuItem())

        self.item_quit = Gtk.MenuItem(label="Quit")
        self.item_quit.connect("activate", self._on_quit)
        self.menu.append(self.item_quit)

        self.menu.show_all()

    def _on_changed(self, _client):
        self._refresh_ui()

    def _refresh_ui(self):
        if self.indicator is None or self.client is None:
            return
        props = self.client.props
        daemon_available = self.client.owner is not None
        connected = bool(props.get("Connected")) and daemon_available
        title = device_title(props)
        status = status_text(props, daemon_available)
        mode = int(props.get("NoiseControlMode", -1)) if connected else -1
        ca = bool(props.get("ConversationalAwareness", False))

        self._updating = True
        self.item_title.set_label(title)
        self.item_status.set_label(status)
        self.item_battery.set_label(battery_text(props) if connected else "Battery: —")
        for item_mode, item in self.mode_items.items():
            item.set_active(item_mode == mode)
            item.set_sensitive(connected)
        self.item_ca.set_active(ca)
        self.item_ca.set_sensitive(connected)
        self._updating = False

        if daemon_available:
            icon = NOISE_MODE_ICONS.get(mode, ICON_FALLBACK)
        else:
            icon = ICON_DISCONNECTED

        desc = f"{title}: {status}"
        if connected:
            desc += f"; {NOISE_MODE_NAMES.get(mode, 'Unknown')}"
        self.indicator.set_icon_full(icon, desc)

        level = lowest_battery(props) if connected else None
        label = f"{level}%" if level is not None else ""
        self.indicator.set_label(label, label or APP_TITLE)

    def _retry_refresh(self):
        if self.client is not None and self.client.owner is None:
            self.client.refresh()
        return True

    def _on_mode_toggled(self, item, mode):
        if self._updating or not item.get_active():
            return
        if self.client is None or not self.client.set_noise_mode(mode):
            GLib.idle_add(self._refresh_ui)

    def _on_ca_toggled(self, item):
        if self._updating:
            return
        if self.client is None or not self.client.set_conversational_awareness(item.get_active()):
            GLib.idle_add(self._refresh_ui)

    def _on_quit(self, _item):
        self.release()
        self.quit()


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="linuxpods-tray",
        description="System tray indicator for the LinuxPods AirPods daemon.",
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"%(prog)s {__version__}",
    )
    parser.parse_args(argv)
    app = TrayApp()
    return app.run([sys.argv[0]])


if __name__ == "__main__":
    sys.exit(main())
