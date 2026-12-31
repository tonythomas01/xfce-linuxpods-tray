# Changelog

All notable changes to this project are documented here.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.0] - 2026-12-31

First release.

### Added

- StatusNotifierItem tray indicator for the LinuxPods daemon built with
  GTK3 and libayatana-appindicator3.
- Menu with device name/model, connection and in-ear state, and battery levels
  for left, right and case (or headphones), including charging state.
- Noise control radio items (Off, Noise Cancellation, Transparency, Adaptive)
  and a Conversational Awareness checkbox, calling the daemon over D-Bus.
- Live updates from D-Bus property-change signals and automatic reconnect /
  retry when the daemon is unavailable.
- Mode-specific SVG tray icons.
- User and system Makefile install targets, desktop entry, autostart entry,
  Fedora spec file and Copr SRPM recipe.
- Unit tests for the state formatting helpers and GitHub Actions CI.

[0.1.0]: https://github.com/tonythomas01/xfce-linuxpods-tray/releases/tag/v0.1.0
