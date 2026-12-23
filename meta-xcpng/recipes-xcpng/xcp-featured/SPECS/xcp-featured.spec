# riscv64 copy of xcp-ng-rpms/xcp-featured (5a5e0e8), built from xcp-featured
# commit 0779b92fda plus Baptiste Le Duc's patch to run without message-switch,
# the combination the RISC-V xen-api build uses (the patch does not apply
# to the v1.1.8 tag).
%global rev 0779b92fda0c03ef42496b368a41ffb6ff057d4b
Name:           xcp-featured
Version:        1.1.8
Release:        20.riscv64.git0779b92fda%{?dist}
Summary:        XCP-ng feature daemon
Group:          System/Hypervisor
License:        ISC
URL:            https://github.com/xcp-ng/xcp-featured
Source0:        xcp-featured-%{rev}.tar.gz
Patch0:         xcp-featured-switchless.patch
Source1:        v6d.service
BuildRequires:  systemd-devel
BuildRequires:  xs-opam-repo
BuildRequires:  xapi-idl-devel
BuildRequires:  xapi-client-devel

%{?systemd_requires}

%description
This package contains an RPC serving daemon, which reports the features
available on an xcp-ng host.

%prep
%autosetup -p1 -n xcp-featured-%{rev}

%build
DESTDIR=%{buildroot} %{__make}

%install
DESTDIR=%{buildroot} LIBEXECDIR=/opt/xensource/libexec %{__make} install
ln -s /opt/xensource/libexec/xcp-featured %{buildroot}/opt/xensource/libexec/v6d
%{__install} -D -m 0644 %{SOURCE1} %{buildroot}%{_unitdir}/v6d.service

%post
%systemd_post v6d.service

%preun
%systemd_preun v6d.service

%postun
%systemd_postun v6d.service

%files
/opt/xensource/libexec/v6d
/opt/xensource/libexec/xcp-featured
%{_unitdir}/v6d.service

%changelog
* Wed Dec 23 2026 Bruno Verachten <gounthar@gmail.com>
- Rebuild against xapi 26.4.0-0.riscv64.20261006.45

* Wed Dec 23 2026 Bruno Verachten <gounthar@gmail.com>
- Rebuild against xapi 26.4.0-0.riscv64.20261006.43

* Tue Dec 22 2026 Bruno Verachten <gounthar@gmail.com>
- Rebuild against xapi 26.4.0-0.riscv64.20261006.41

* Tue Dec 22 2026 Bruno Verachten <gounthar@gmail.com>
- Rebuild against xapi 26.4.0-0.riscv64.20261006.40

* Thu Dec 17 2026 Bruno Verachten <gounthar@gmail.com>
- Rebuild against xapi 26.4.0-0.riscv64.20261006.39

* Sun Dec 13 2026 Bruno Verachten <gounthar@gmail.com> - 1.1.8-15
- Bump the release: rebuilt against xapi 26.4.0-0.riscv64.20261006.37
  (BuildRequires xapi-client-devel)

* Sat Dec 12 2026 Bruno Verachten <gounthar@gmail.com> - 1.1.8-14
- Bump the release: rebuilt against xapi 26.4.0-0.riscv64.20261006.36
  (BuildRequires xapi-client-devel)

* Fri Dec 11 2026 Bruno Verachten <gounthar@gmail.com>
- Bump the release: the first rebuild with the +bN autorev suffix
  sorts below the round-34 build, which had none

* Thu Dec 10 2026 Bruno Verachten <gounthar@gmail.com> - 1.1.8-12
- Bump the release: round 34 rebuilds this package against xapi
  26.4.0-0.riscv64.20261006.34 (BuildRequires xapi-client-devel)

* Mon Dec 07 2026 Bruno Verachten <gounthar@gmail.com> - 1.1.8-11
- Bump the release: round 32 rebuilds this package against Xen 080cf848a3

* Mon Dec 07 2026 Bruno Verachten <gounthar@gmail.com> - 1.1.8-10
- Bump the release: round 31 rebuilds this package against the Xen
  package with the new hypervisor config

* Mon Dec 07 2026 Bruno Verachten <gounthar@gmail.com> - 1.1.8-9
- Bump the release: round 30 rebuilds this package against Xen 434d236014

* Mon Dec 07 2026 Bruno Verachten <gounthar@gmail.com> - 1.1.8-8
- Bump the release: round 28 rebuilds this package against Xen c14f93aa8d

* Sun Dec 06 2026 Bruno Verachten <gounthar@gmail.com> - 1.1.8-7
- Bump the release: round 26 rebuilt this package without one, so dnf kept round 25's binary

* Fri Feb 20 2026 Philippe Coval <philippe.coval@vates.tech> - 1.1.8-6
- Rebuild with XAPI 26.1.3-1.2 (with openssl-3)

* Thu Feb 18 2026 Pau Ruiz Safont <pr.safont@vates.tech> - 1.1.8-5
- Rebuild with XAPI 26.1.3-1.1

* Mon Feb 02 2026 Pau Ruiz Safont <pr.safont@vates.tech> - 1.1.8-4
- Rebuild for XAPI 26.0.0-1.1

* Mon Nov 24 2025 Pau Ruiz Safont <pr.safont@vates.tech> - 1.1.8-3
- Rebuild for xapi-25.33.1-2.1.xcpng8.3

* Tue Sep 09 2025 Samuel Verschelde <stormi-xcp@ylix.fr> - 1.1.8-2
- Rebuild for XAPI 25.27.0-2.1

* Thu Apr 24 2025 Gaëtan Lehmann <gaetan.lehmann@vates.tech> - 1.1.8-1
- Update to 1.1.8

* Tue Aug 13 2024 Samuel Verschelde <stormi-xcp@ylix.fr> - 1.1.7-3
- Rebuild for updated ocaml and xapi

* Wed Jun 19 2024 Samuel Verschelde <stormi-xcp@ylix.fr> - 1.1.7-2
- Rebuild for xapi-24.14.0-1.1.xcpng8.3

* Wed Jun 12 2024 Benjamin Reis <benjamin.reis@vates.tech> - 1.1.7-1
- Update to 1.1.7

* Tue Apr 16 2024 Samuel Verschelde <stormi-xcp@ylix.fr> - 1.1.6-4
- Rebuild for xapi-24.11.0-1.1.xcpng8.3

* Fri Jan 26 2024 Samuel Verschelde <stormi-xcp@ylix.fr> - 1.1.6-3
- Rebuild for xapi-23.31.0-1.1.xcpng8.3

* Wed Sep 27 2023 Samuel Verschelde <stormi-xcp@ylix.fr> - 1.1.6-2
- Rebuild for xapi-23.25.0-1.1.xcpng8.3

* Fri Sep 22 2023 Benjamin Reis <benjamin.reis@vates.fr> - 1.1.6-1
- Update to 1.1.6

* Fri Mar 03 2023 Samuel Verschelde <stormi-xcp@ylix.fr> - 1.1.5-3
- Rebuild for xapi-23.3.0-1.1.xcpng8.3

* Wed Jan 18 2023 Samuel Verschelde <stormi-xcp@ylix.fr> - 1.1.5-2
- Rebuild for updated XAPI

* Fri Jan 13 2023 Benjamin Reis <benjamin.reis@vates.fr> - 1.1.5-1
- Update to 1.1.5

* Tue Dec 20 2022 Samuel Verschelde <stormi-xcp@ylix.fr> - 1.1.4-2
- Rebuild for updated XAPI

* Thu Oct 27 2022 Benjamin Reis <benjamin.reis@vates.fr> - 1.1.4-1
- Update to 1.1.4

* Fri Sep 16 2022 Samuel Verschelde <stormi-xcp@ylix.fr> - 1.1.3-4
- Rebuild for XCP-ng 8.3 alpha
- Update Buildrequires: ocaml-xcp-idl-devel => xapi-idl-devel

* Tue Jan 11 2022 Samuel Verschelde <stormi-xcp@ylix.fr> - 1.1.3-3
- Rebuild for XCP-ng 8.2.1

* Wed Sep 08 2021 Samuel Verschelde <stormi-xcp@ylix.fr> - 1.1.3-2
- Rebuild to take new(ish) feature from XAPI into account (pool secret rotation)
- Static linking is evil!

* Mon Jul 06 2020 Samuel Verschelde <stormi-xcp@ylix.fr> - 1.1.3-1
- Update to 1.1.3 which @benjamreis ported from jbuilder to dune 2

* Wed Jul 01 2020 Samuel Verschelde <stormi-xcp@ylix.fr> - 1.1.1-4
- Rebuild for XCP-ng 8.2

* Thu May 09 2019 Samuel Verschelde <stormi-xcp@ylix.fr> - 1.1.1-3
- Rebuild for XCP-ng 8.0

* Tue Jan 22 2019 Samuel Verschelde <stormi-xcp@ylix.fr> - 1.1.1-2
- Rebuild for new XAPI with ZSTD support

* Fri Oct 12 2018 Samuel Verschelde <stormi-xcp@ylix.fr> - 1.1.1-1
- New version 1.1.1 that does not report Corosync as available anymore,
  since it is a feature that relies on proprietary packages that we
  don't provide.

* Thu Sep 13 2018 Samuel Verschelde <stormi-xcp@ylix.fr> - 1.1.0-3
- Rebuild for XCP-ng 7.6.0

* Tue Jul 24 2018 Samuel Verschelde <stormi-xcp@ylix.fr> - 1.1.0-2
- Fix upgrade from previous version (no more removed symlink)
- Add systemd requires for scriptlets
- Fix paths

* Mon Jul 02 2018 John Else <john.else@gmail.com> - 1.1.0-1
- Update to build against new RPC library

* Wed Apr 25 2018 John Else <john.else@gmail.com> - 1.0.1-2
- Prevent symlink deletion on upgrade

* Mon Apr 09 2018 John Else <john.else@gmail.com> - 1.0.1-1
- Add additional feature flags

* Sun Mar 25 2018 John Else <john.else@gmail.com> - 1.0.0-1
- Initial package
