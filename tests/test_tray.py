"""Unit tests for the pure formatting helpers in linuxpods_tray.tray."""

import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from linuxpods_tray import tray  # noqa: E402


class BatteryTextTests(unittest.TestCase):
    def test_full_props(self):
        props = {
            "LeftBatteryAvailable": True, "LeftBatteryLevel": 78, "LeftBatteryCharging": False,
            "RightBatteryAvailable": True, "RightBatteryLevel": 76, "RightBatteryCharging": True,
            "CaseBatteryAvailable": False,
        }
        self.assertEqual(
            tray.battery_text(props),
            "Battery: Left 78% · Right 76% (charging) · Case —",
        )
        self.assertEqual(tray.lowest_battery(props), 76)

    def test_headset(self):
        props = {
            "HeadsetBatteryAvailable": True,
            "HeadsetBatteryLevel": 55,
            "HeadsetBatteryCharging": False,
        }
        self.assertEqual(tray.battery_text(props), "Battery: Headphones 55%")
        self.assertEqual(tray.lowest_battery(props), 55)

    def test_empty(self):
        self.assertEqual(tray.battery_text({}), "Battery: —")
        self.assertIsNone(tray.lowest_battery({}))


class StatusTextTests(unittest.TestCase):
    def test_disconnected(self):
        self.assertEqual(
            tray.status_text({"Connected": False}, True),
            "Disconnected",
        )

    def test_daemon_unavailable(self):
        self.assertEqual(
            tray.status_text({}, False),
            "LinuxPods daemon unavailable",
        )

    def test_connected_ear_states(self):
        props = {"Connected": True, "LeftPodInEar": True, "RightPodInEar": True}
        self.assertEqual(tray.status_text(props, True), "Connected · both in ear")
        props = {"Connected": True, "LeftPodInEar": True, "RightPodInEar": False}
        self.assertEqual(tray.status_text(props, True), "Connected · left in ear")
        props = {
            "Connected": True,
            "LeftPodInEar": False, "RightPodInEar": False,
            "LeftPodInCase": True, "RightPodInCase": True,
        }
        self.assertEqual(tray.status_text(props, True), "Connected · in case")


class DeviceTitleTests(unittest.TestCase):
    def test_title_with_model(self):
        self.assertEqual(
            tray.device_title({"DeviceName": "AirPods Pro", "DeviceModel": "A3063"}),
            "AirPods Pro (A3063)",
        )

    def test_title_fallback(self):
        self.assertEqual(tray.device_title({}), "AirPods")


class NoiseModeTests(unittest.TestCase):
    def test_mode_mapping(self):
        self.assertEqual(
            tray.NOISE_MODE_NAMES,
            {0: "Off", 1: "Noise Cancellation", 2: "Transparency", 3: "Adaptive"},
        )
        self.assertEqual(tray.NOISE_MODE_ICONS[1], "linuxpods-tray-anc")


if __name__ == "__main__":
    unittest.main()
