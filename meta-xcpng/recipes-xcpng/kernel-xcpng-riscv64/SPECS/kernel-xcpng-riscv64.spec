# riscv64 dom0 kernel for Xen, from the RISC-V Linux tree (Baptiste Le
# Duc's linux-xen-riscv 6.18-xen-guest-support branch, 048308d86) plus the
# gounthar/xcpng-riscv64 fixes under review there (PRs #2-#5: gnttab init,
# unmap_domain_gfn_range, kbdfront in xen_defconfig, upcall ack). The tree
# is branch dom0/all-fixes-20261007 of gounthar/linux-xen-riscv.
#
# kernel-xcpng (4.19, x86) does not apply here, and Kitten's own 6.12
# kernel has no Xen support at all (no CONFIG_XEN in its config). The
# config is the one the lab dom0 kernel was built with (Xen backends,
# bridge and the root disk drivers built in, so no initramfs), plus the
# options a Debian or Ubuntu server guest expects (Source2), with three
# more changes: no debug info (it only feeds debuginfo, which this spec does
# not package, and makes every object larger to build under emulation),
# a fixed LOCALVERSION, and the Xen keyboard frontend built in (the lab
# config has the whole misc input menu off, so guests on this kernel
# never connected vkbd).
#
# Xen loads this kernel as the dom0 module: install it where the boot
# setup can find it. No kernel-install and no initramfs. Experimental.

%global rev e42e2d799
%global krel 0.riscv64.20261011.git%{rev}
%global uname %{version}-%{krel}.riscv64
%global debug_package %{nil}

Name:    kernel-xcpng-riscv64
Version: 6.18.0
Release: %{krel}.7%{?dist}
Summary: Linux kernel for a Xen dom0 on riscv64 (experimental)
License: GPL-2.0-only
URL:     https://github.com/gounthar/linux-xen-riscv/tree/dom0/all-fixes-20261007
Source0: linux-xen-riscv64-%{rev}.tar.gz
Source1: kernel-xcpng-riscv64.config
Source2: kernel-xcpng-riscv64-server.config
# gounthar/linux-xen-riscv 61821958063d (fix/riscv-k3-sip-rmw)
Patch0:  0001-riscv-xen-clear-sip-bits-with-a-plain-write.patch
# xcpng-riscv64-stack patches/linux-xen-riscv/fix/riscv-xen-{privcmd-sum,dt-detect}
Patch1:  0002-riscv-xen-let-Xen-access-user-memory-during-privcmd.patch
Patch2:  0003-riscv-detect-Xen-from-the-device-tree.patch
# gounthar/linux-xen-riscv 10ab123b2052 (k3/dom0-kernel)
Patch3:  0004-riscv-xen-set-sstatus.SUM-around-HYPERVISOR_dm_op.patch
ExclusiveArch: riscv64

BuildRequires: gcc
BuildRequires: make
BuildRequires: bc
BuildRequires: bison
BuildRequires: flex
BuildRequires: perl-interpreter
BuildRequires: python3
BuildRequires: openssl-devel
BuildRequires: elfutils-libelf-devel
BuildRequires: kmod
BuildRequires: gzip
BuildRequires: diffutils
BuildRequires: findutils

Requires(post): kmod
Provides: kernel-uname-r = %{uname}

%description
Linux 6.18 with the RISC-V Xen guest and dom0 support of the
linux-xen-riscv tree, configured for the dom0 of XCP-ng on RISC-V. Xen
loads it as the dom0 kernel. Experimental: for the XCP-ng on RISC-V work,
not for production.

%prep
%setup -q -n linux-xen-riscv64-%{rev}
%patch -P 0 -p1
%patch -P 1 -p1
%patch -P 2 -p1
%patch -P 3 -p1

%build
cp %{SOURCE1} .config
scripts/kconfig/merge_config.sh -m -O . .config %{SOURCE2}
scripts/config --file .config \
  --set-str LOCALVERSION "-%{krel}.riscv64" -d LOCALVERSION_AUTO \
  -d DEBUG_INFO_DWARF5 -d DEBUG_INFO_DWARF4 -d DEBUG_INFO_DWARF_TOOLCHAIN_DEFAULT \
  -e DEBUG_INFO_NONE \
  -e INPUT_MISC -e INPUT_XEN_KBDDEV_FRONTEND
%{__make} olddefconfig
# olddefconfig drops an option whose dependencies are not met, silently
missing=$(grep "^CONFIG_" %{SOURCE2} | grep -vxFf .config || :)
test -z "$missing" || { echo "options not applied: $missing" >&2; exit 1; }
test "$(%{__make} -s kernelrelease)" = "%{uname}"
%{make_build} Image.gz modules

%install
install -d -m 755 %{buildroot}/boot
install -m 644 arch/riscv/boot/Image.gz %{buildroot}/boot/vmlinuz-%{uname}
install -m 644 System.map %{buildroot}/boot/System.map-%{uname}
install -m 644 .config %{buildroot}/boot/config-%{uname}
# Stable name for the U-Boot boot script on the dom0 disk, as the x86
# kernel.spec ships /boot/vmlinuz-<short>-xen
ln -s vmlinuz-%{uname} %{buildroot}/boot/vmlinuz-xcpng
%{__make} INSTALL_MOD_PATH=%{buildroot} INSTALL_MOD_STRIP=1 DEPMOD=/bin/true modules_install
rm -f %{buildroot}/lib/modules/%{uname}/build %{buildroot}/lib/modules/%{uname}/source

%post
/sbin/depmod -a %{uname}

%files
/boot/vmlinuz-%{uname}
/boot/System.map-%{uname}
/boot/config-%{uname}
/boot/vmlinuz-xcpng
/lib/modules/%{uname}

%changelog
* Tue Dec 22 2026 Bruno Verachten <gounthar@gmail.com> - 6.18.0-0.riscv64.20261011.gite42e2d799.7
- Let Xen access user memory during privcmd hypercalls. Without this,
  xenstored, xl and the whole toolstack fail on a dom0 that boots this
  package. Do the same for dm_op, which device models such as QEMU use
- Detect Xen from the device tree instead of assuming it
- Turn on the options that Debian and Ubuntu server guests expect and the
  lab config lacked: nftables and iptables tables, SquashFS, XFS, FUSE,
  quotas, multipath, dm-crypt, RAID, TUN, WireGuard, bonding, zram and
  more, nearly all as modules. Start AppArmor (it was built, but not in
  CONFIG_LSM). Refs gounthar/xcpng-riscv64-stack#423

* Fri Dec 11 2026 Bruno Verachten <gounthar@gmail.com>
- Bump the release: the first rebuild with the +bN autorev suffix
  sorts below the round-34 build, which had none

* Mon Dec 07 2026 Bruno Verachten <gounthar@gmail.com> - 6.18.0-0.riscv64.20261011.gite42e2d799.3
- Build the Xen keyboard frontend in (INPUT_MISC, INPUT_XEN_KBDDEV_FRONTEND).
  The lab config had the misc input menu off, so a guest booted on this
  kernel had no driver for its vkbd device, which stayed at state 1.
  Built in rather than modular: these guests have no initramfs and
  often no udev.

* Sun Dec 06 2026 Bruno Verachten <gounthar@gmail.com> - 6.18.0-0.riscv64.20261011.gite42e2d799.2
- Clear sip bits with a read and a plain write instead of csrrc. On the
  SpacemiT K3 and V100 harts, csrrc/csrrs on a guest's sip also clears
  the other pending bits, so an IPI arriving with a Xen upcall was lost
  and the vCPU slept until its next timer (guest stalls, slow xenbus,
  hung clean shutdowns: gounthar/xcpng-riscv64-stack#290)

* Sun Oct 11 2026 Bruno Verachten <gounthar@gmail.com> - 6.18.0-0.riscv64.20261011.gite42e2d799.1
- Ship /boot/vmlinuz-xcpng, a stable name for the U-Boot boot script

* Sun Oct 11 2026 Bruno Verachten <gounthar@gmail.com> - 6.18.0-0.riscv64.20261011.gite42e2d799
- First riscv64 dom0 kernel build (experimental)
