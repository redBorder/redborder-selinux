Name: redborder-selinux
Version: %{__version}
Release: %{__release}%{?dist}
BuildArch: noarch
Summary: redborder selinux

Requires: policycoreutils-python-utils libselinux-utils
BuildRequires: policycoreutils-python-utils libselinux-utils

License: AGPL 3.0
URL: https://github.com/redBorder/redborder-selinux
Source0: %{name}-%{version}.tar.gz

%description
%{summary}

%prep
%setup -qn %{name}-%{version}

%build
mkdir -p build
/usr/bin/checkmodule -M -m -o build/redborder-manager.mod resources/selinux-policies/redborder-manager.te
/usr/bin/semodule_package -o build/redborder-manager.pp -m build/redborder-manager.mod
/usr/bin/checkmodule -M -m -o build/redborder-ips.mod resources/selinux-policies/redborder-ips.te
/usr/bin/semodule_package -o build/redborder-ips.pp -m build/redborder-ips.mod
/usr/bin/checkmodule -M -m -o build/redborder-proxy.mod resources/selinux-policies/redborder-proxy.te
/usr/bin/semodule_package -o build/redborder-proxy.pp -m build/redborder-proxy.mod
/usr/bin/checkmodule -M -m -o build/redborder-intrusion.mod resources/selinux-policies/redborder-intrusion.te
/usr/bin/semodule_package -o build/redborder-intrusion.pp -m build/redborder-intrusion.mod
/usr/bin/checkmodule -M -m -o build/redborder-scanner.mod resources/selinux-policies/redborder-scanner.te
/usr/bin/semodule_package -o build/redborder-scanner.pp -m build/redborder-scanner.mod -f resources/selinux-policies/redborder-scanner.fc

%install
mkdir -p %{buildroot}/etc/selinux
install -D -m 0644 build/redborder-manager.pp %{buildroot}/etc/selinux/
install -D -m 0644 build/redborder-ips.pp %{buildroot}/etc/selinux/
install -D -m 0644 build/redborder-proxy.pp %{buildroot}/etc/selinux/
install -D -m 0644 build/redborder-intrusion.pp %{buildroot}/etc/selinux/
install -D -m 0644 build/redborder-scanner.pp %{buildroot}/etc/selinux/

%pre

%post
case "$1" in
  1)
    # This is an initial install.
    :
  ;;
  2)
    # This is an upgrade: load again the module of each redborder package
    # installed, when SELinux is not disabled. The modules of the packages
    # that are not installed are left as they are.
    for module in redborder-manager redborder-ips redborder-proxy redborder-intrusion; do
      rpm -q "$module" &>/dev/null || continue
      if semodule -l | grep -qx "$module"; then
        semodule -r "$module"
      fi
      if getenforce | grep -qv Disabled; then
        semodule -i "/etc/selinux/$module.pp"
      fi
    done
  ;;
esac

if getenforce 2>/dev/null | grep -qv Disabled; then
  semodule -i /etc/selinux/redborder-scanner.pp
  [ -e /usr/lib/redborder/bin/rb-scanner ] && restorecon /usr/lib/redborder/bin/rb-scanner 2>/dev/null || :
fi

%files
%defattr(0644,root,root)
/etc/selinux/redborder-manager.pp
/etc/selinux/redborder-ips.pp
/etc/selinux/redborder-proxy.pp
/etc/selinux/redborder-intrusion.pp
/etc/selinux/redborder-scanner.pp

%doc

%changelog
* Wed Jun 25 2025 Miguel Álvarez <malvarez@redborder.com> -
- adding intrusion
* Wed Oct 30 2024 David Vanhoucke <dvanhoucke@redborder.com> - 0.0.2-1
- adding proxy
* Fri Mar 22 2024 David Vanhoucke <dvanhoucke@redborder.com> - 0.0.1-1
- first spec version
