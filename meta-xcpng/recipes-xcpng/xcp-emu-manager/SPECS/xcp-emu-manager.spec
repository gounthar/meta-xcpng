# XCP-ng's emu-manager for the riscv64 dom0: xenopsd starts it to suspend,
# resume and migrate a guest, and it drives xenguest.
#
# Differences from XCP-ng's package: xcp-ng-generic-lib is linked in, as
# nothing else uses it here, and the program goes where the riscv64 Xen
# package puts xenguest.
%global debug_package %{nil}
%global genver 1.2.1

Name:    xcp-emu-manager
Version: 1.2.1
Release: 4.riscv64.1%{?dist}
Summary: Tool used for managing xenguest
License: GPL-3.0-only
URL:     https://github.com/xcp-ng/xcp-emu-manager
Source0: %{name}-%{version}.tar.gz
# xcp-ng/xcp-ng-generic-lib 935842a0bf0d
Source1: xcp-ng-generic-lib-%{genver}.tar.gz
# Accept little-endian RISC-V
Patch0:  xcp-ng-generic-lib-riscv-endian.patch

BuildRequires: cmake
BuildRequires: gcc
BuildRequires: json-c-devel
BuildRequires: libempserver-devel
BuildRequires: make
Requires: xen-tools >= 4.23.0-0.riscv64.20261226.14
# An older Xen can't save a guest. xenopsd-xc needs xcpng-riscv64-dom0 >= 1.0.0-7,
# which needs this package: so the floor here covers an update of XAPI alone too.
Requires: xen-hypervisor >= 4.23.0-0.riscv64.20261226.14
Provides: emu-manager = %{version}-%{release}

%description
Handles suspend, resume and migration of guests for the xapi toolstack.

%prep
%setup -q -a 1
cd xcp-ng-generic-lib-%{genver}
%patch -P 0 -p1

%build
P=$PWD/inst
cmake -S xcp-ng-generic-lib-%{genver} -B gen -DBUILD_SHARED_LIBS=OFF \
    -DENABLE_STACKTRACE_BFD=OFF -DENABLE_VALGRIND=OFF \
    -DCMAKE_INSTALL_PREFIX=$P -DCMAKE_BUILD_TYPE=Release \
    -DCMAKE_C_FLAGS="%{optflags}"
cmake --build gen
cmake --install gen
cmake -S . -B emu -DCMAKE_PREFIX_PATH=$P -DCMAKE_INSTALL_PREFIX=%{_prefix} \
    -DCMAKE_BUILD_TYPE=Release -DCMAKE_C_FLAGS="%{optflags} -isystem $P/include" \
    -DCMAKE_EXE_LINKER_FLAGS="%{build_ldflags} -L$P/lib -L$P/lib64"
cmake --build emu

%install
install -D -m 755 "$(find emu -name emu-manager -type f)" \
    %{buildroot}%{_libexecdir}/xen/bin/emu-manager

%files
%license LICENSE
%{_libexecdir}/xen/bin/emu-manager

%changelog
* Sat Dec 26 2026 Bruno Verachten <gounthar@gmail.com> - 1.2.1-4.riscv64.1
- Require the Xen hypervisor that can save a guest

* Sat Dec 26 2026 Bruno Verachten <gounthar@gmail.com> - 1.2.1-3.riscv64.1
- First riscv64 package, for xe vm-suspend, vm-resume and vm-migrate
