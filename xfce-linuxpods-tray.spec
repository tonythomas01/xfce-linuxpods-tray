Name:           xfce-linuxpods-tray
Version:        0.1.0
Release:        1%{?dist}
Summary:        System tray indicator for the LinuxPods AirPods daemon

License:        MIT
URL:            https://github.com/tonythomas01/xfce-linuxpods-tray
# Source tarball is created from the repo checkout by .copr/Makefile
Source0:        %{name}-%{version}.tar.gz

BuildArch:      noarch

BuildRequires:  desktop-file-utils
BuildRequires:  python3
Requires:       python3
Requires:       python3-gobject
Requires:       gtk3
Requires:       libayatana-appindicator-gtk3
Requires:       linuxpods

%description
A small GTK3 system tray indicator for the headless linuxpods AirPods daemon.
LinuxPods ships its native GUI as a KDE Plasma 6 widget; xfce-linuxpods-tray
provides the missing tray UI for Xfce and other desktops with a
StatusNotifierItem tray, showing battery state and switching noise control
modes (Off, Noise Cancellation, Transparency, Adaptive) and Conversational
Awareness through the LinuxPods D-Bus API.


%prep
%autosetup -n %{name}-%{version}


%build
# nothing to compile - pure Python


%install
install -Dm755 linuxpods_tray/tray.py %{buildroot}%{_bindir}/linuxpods-tray
install -Dm644 linuxpods-tray.desktop %{buildroot}%{_datadir}/applications/linuxpods-tray.desktop
for icon in icons/linuxpods-tray-*.svg; do
  install -Dm644 "$icon" %{buildroot}%{_datadir}/icons/hicolor/scalable/apps/$(basename "$icon")
done


%check
desktop-file-validate %{buildroot}%{_datadir}/applications/linuxpods-tray.desktop
python3 -m py_compile linuxpods_tray/tray.py


%files
%{_bindir}/linuxpods-tray
%{_datadir}/applications/linuxpods-tray.desktop
%{_datadir}/icons/hicolor/scalable/apps/linuxpods-tray-*.svg
%license LICENSE
%doc README.md CHANGELOG.md


%changelog
* Thu Dec 31 2026 Tony Thomas <01tonythomas@gmail.com> - 0.1.0-1
- First package of xfce-linuxpods-tray 0.1.0
