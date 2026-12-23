# riscv64 copy of xcp-ng-rpms/vncterm (383229b): BuildRequires
# xen-dom0-libs-devel, the package that provides xen-libs-devel in
# xen-riscv64 (BitBake does not map Provides:).
# Patch0 adds -g/--geometry COLSxLINES; the default stays 80x24.
# Patch2 draws the nearest glyph for characters the font lacks, instead of ?.
# Patch1 lets AltGr characters (AZERTY | \ { } [ ] @ # ~) reach the text console.
%global package_speccommit da356c77e70ef4ff96579e1e077b452ed85af5e9
%global package_srccommit v10.2.2
Summary: vncterm tty to vnc utility
Name: vncterm
Version: 10.2.2
Release: 16%{?xsrel}%{?dist}
License: GPL
Group: System/Hypervisor
Source0: vncterm-10.2.2.tar.gz
Patch0: 0001-Add-geometry-to-set-the-terminal-size.patch
Patch1: 0002-Type-AltGr-characters-in-the-text-console.patch
Patch2: 0003-Draw-a-stand-in-for-characters-the-console-font-lack.patch
BuildRequires: xen-dom0-libs-devel
BuildRequires: systemd
BuildRequires: gcc
%{?_cov_buildrequires}
# For its keymaps, without which vncterm does not start
Requires: qemu
Requires(pre): shadow-utils
Requires(post): systemd
Requires(preun): systemd
Requires(postun): systemd

%description
This package contains the vncterm utility

%prep
%autosetup -p1
%{?_cov_prepare}

%build
%{?_cov_wrap} %{__make}

%install
%{__rm} -rf %{buildroot}
%{__install} -d %{buildroot}%{_libdir}/xen/bin
%{__install} -d %{buildroot}/opt/xensource/libexec
%{__install} -d %{buildroot}%{_unitdir}
%{__install} -m 755 %{name} %{buildroot}%{_libdir}/xen/bin
%{__install} -m 755 dom0term/dom0term.sh %{buildroot}/opt/xensource/libexec
%{__install} -m 755 dom0term/%{name}-wrapper %{buildroot}/opt/xensource/libexec
%{__install} -m 644 dom0term/dom0term.service %{buildroot}%{_unitdir}
%{__install} -d %{buildroot}%{_var}/xen/%{name}
%{?_cov_install}

%clean
%{__rm} -rf %{buildroot}

%pre
/usr/bin/getent passwd vncterm >/dev/null 2>&1 || /usr/sbin/useradd \
    -M -U -r \
    -s /sbin/nologin \
    -d / \
    vncterm >/dev/null 2>&1 || :
/usr/bin/getent passwd vncterm_base >/dev/null 2>&1 || /usr/sbin/useradd \
    -M -U -r \
    -s /sbin/nologin \
    -d / \
    -u 131072 \
    vncterm_base >/dev/null 2>&1 || :

%post
grep -xq 'pts/0' /etc/securetty || echo 'pts/0' >>/etc/securetty
%systemd_post dom0term.service

%preun
%systemd_preun dom0term.service

%postun
%systemd_postun_with_restart dom0term.service

%files
%defattr(-,root,root,-)
%{_libdir}/xen/bin/%{name}
/opt/xensource/libexec/dom0term.sh
/opt/xensource/libexec/%{name}-wrapper
%{_unitdir}/dom0term.service
%dir %{_var}/xen/%{name}

%{?_cov_results_package}

%changelog
* Wed Dec 23 2026 Bruno Verachten <gounthar@gmail.com>
- Require qemu again: without its keymaps vncterm does not start
  (gounthar/xcpng-riscv64-stack#452)

* Wed Dec 23 2026 Bruno Verachten <gounthar@gmail.com>
- Rebuild against Xen 4.23.0-0.riscv64.20261217.5

* Tue Dec 22 2026 Bruno Verachten <gounthar@gmail.com>
- Rebuild against Xen 4.23.0-0.riscv64.20261217.4

* Tue Dec 22 2026 Bruno Verachten <gounthar@gmail.com>
- Rebuild against Xen 4.23.0-0.riscv64.20261217.2

* Thu Dec 17 2026 Bruno Verachten <gounthar@gmail.com>
- Rebuild against Xen 4.23.0-0.riscv64.20261217.1 (XSA-533, XSA-541)

* Sun Dec 13 2026 Bruno Verachten <gounthar@gmail.com>
- Rebuild against the release (CONFIG_DEBUG off) Xen 4.23.0-0.riscv64.20261207.6
  (gounthar/xcpng-riscv64-stack#358)

* Fri Dec 11 2026 Bruno Verachten <gounthar@gmail.com>
- Bump the release: the first rebuild with the +bN autorev suffix
  sorts below the round-34 build, which had none

* Mon Dec 07 2026 Bruno Verachten <gounthar@gmail.com> - 10.2.2-9
- Bump the release: round 32 rebuilds this package against Xen 080cf848a3

* Mon Dec 07 2026 Bruno Verachten <gounthar@gmail.com> - 10.2.2-8
- Bump the release: round 31 rebuilds this package against the Xen
  package with the new hypervisor config

* Mon Dec 07 2026 Bruno Verachten <gounthar@gmail.com> - 10.2.2-7
- Bump the release: round 30 rebuilds this package against Xen 434d236014

* Mon Dec 07 2026 Bruno Verachten <gounthar@gmail.com> - 10.2.2-6
- Bump the release: round 28 rebuilds this package against Xen c14f93aa8d

* Sun Dec 06 2026 Bruno Verachten <gounthar@gmail.com> - 10.2.2-5
- Bump the release: round 26 rebuilt this package without one, so dnf kept round 25's binary

* Sun Oct 04 2026 Bruno Verachten <gounthar@gmail.com> - 10.2.2-4
- Draw a stand-in for characters the console font lacks (xentop-ng frames and bars)

* Sun Oct 04 2026 Bruno Verachten <gounthar@gmail.com> - 10.2.2-3
- Type AltGr characters in the text console (| and friends on AZERTY)

* Sun Oct 04 2026 Bruno Verachten <gounthar@gmail.com> - 10.2.2-2
- Add -g/--geometry to set the terminal size (default unchanged, 80x24)

* Fri Aug 30 Lin Liu <Lin.Liu01@cloud.com> - 10.2.2-1
- CP-50733: Fix misleading-indentation

* Fri Jan 26 2024 Andrew Cooper <andrew.cooper3@citrix.com> - 10.2.1-2
- Rebuild against libxenstore.so.4

* Thu Jun 29 2023 Per Bilse <per.bilse@citrix.com> - 10.2.1-1
- CP-41049: Safely remove /proc/xen from dom0

* Tue Feb 15 2022 Ross Lagerwall <ross.lagerwall@citrix.com> - 10.2.0-3
- CP-38416: Enable static analysis

* Fri Feb 21 2020 Steven Woods <steven.woods@citrix.com> - 10.2.0-2
- CP33120: Add Coverity build macros

* Wed Mar 27 2019 Ross Lagerwall <ross.lagerwall@citrix.com> - 10.2.0-1
- Use xenstored.service rather than socket
- Specify coredump limit in unit rather than wrapper script
- CA-308916: Remove special coredump handling

* Fri Jan 18 2019 Edwin Török <edvin.torok@citrix.com> - 10.1.0-1
- CA-308198: qemu-trad was dropped, update vncterm to use keymaps from upstream qemu instead

