# riscv64 dom0 kernel for Xen, from the RISC-V Linux tree (Baptiste Le
# Duc's linux-xen-riscv 6.18-xen-guest-support branch, 048308d86) plus the
# gounthar/xcpng-riscv64 fixes under review there (PRs #2-#5: gnttab init,
# unmap_domain_gfn_range, kbdfront in xen_defconfig, upcall ack). The tree
# is branch dom0/all-fixes-6.18.71 of gounthar/linux-xen-riscv, its 21 commits
# moved from Linux 6.18.0 to 6.18.71.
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

%global rev 427dedb58
%global krel 0.riscv64.20261231.git%{rev}
%global pkgrel 29
# The package's release, with the +bN of a rebuild, so that any two builds have
# their own files and can be installed together
%global klocal %{krel}.%{pkgrel}%{?autorev}.riscv64
%global uname %{version}-%{klocal}
%global debug_package %{nil}
# Point /boot/vmlinuz-xcpng to the newest kernel that has an initrd, or to the
# newest one if none has any. For the scriptlets that can't just take their own.
%global pick_link k= i= \
for f in $(ls /boot | grep '^vmlinuz-[0-9.]*-0\\.riscv64\\.' | sort -V); do \
  k=$f \
  [ ! -s "/boot/initrd-${f#vmlinuz-}.img" ] || i=$f \
done \
k=${i:-$k} \
if [ -n "$k" ]; then ln -sfn "$k" /boot/vmlinuz-xcpng; else rm -f /boot/vmlinuz-xcpng; fi

Name:    kernel-xcpng-riscv64
Version: 6.18.71
Release: %{krel}.%{pkgrel}%{?dist}
Summary: Linux kernel for a Xen dom0 on riscv64 (experimental)
License: GPL-2.0-only
URL:     https://github.com/gounthar/linux-xen-riscv/tree/dom0/all-fixes-6.18.71
Source0: linux-xen-riscv64-%{rev}.tar.gz
Source1: kernel-xcpng-riscv64.config
Source2: kernel-xcpng-riscv64-server.config
Source3: kernel-xcpng-riscv64-v100.config
# gounthar/linux-xen-riscv 61821958063d (fix/riscv-k3-sip-rmw)
Patch0:  0001-riscv-xen-clear-sip-bits-with-a-plain-write.patch
# xcpng-riscv64-stack patches/linux-xen-riscv/fix/riscv-xen-{privcmd-sum,dt-detect}
Patch1:  0002-riscv-xen-let-Xen-access-user-memory-during-privcmd.patch
Patch2:  0003-riscv-detect-Xen-from-the-device-tree.patch
# gounthar/linux-xen-riscv 10ab123b2052 (k3/dom0-kernel)
Patch3:  0004-riscv-xen-set-sstatus.SUM-around-HYPERVISOR_dm_op.patch
# gounthar/linux-xen-riscv fix/riscv-xen-p2m-gfp (8a72f4fc65fd): a dom0 whose
# PCIe devices do DMA, such as the SpacemiT V100
Patch4:  0005-riscv-xen-track-foreign-grant-mappings-in-the-p2m.patch
Patch5:  0006-riscv-xen-use-swiotlb-xen-for-DMA-in-a-direct-mapped.patch
Patch6:  0007-riscv-xen-keep-frame-numbers-unsigned-long-in-xen_ar.patch
Patch7:  0008-xen-grant-table-let-callers-pick-the-gfp-of-the-fore.patch
# The guest's date (gounthar/xcpng-riscv64-stack#424), and IPIs lost during an
# event upcall (#397)
Patch8:  0009-riscv-xen-implement-the-wallclock.patch
Patch9:  0010-riscv-xen-don-t-lose-an-IPI-that-arrives-during-an-u.patch
# The kernel could panic when the grant table grew while some grants were free
Patch10: 0011-xen-grants-fix-the-free-list-when-growing-the-table.patch
# Suspend, resume and migration as a guest (gounthar/xcpng-riscv64-stack#516)
Patch11: 0012-riscv-xen-let-a-guest-suspend.patch
Patch12: 0013-riscv-xen-resume-in-another-domain.patch
# A VM's virtual sound card (gounthar/xcpng-riscv64-stack#529)
Patch13: 0014-ALSA-virtio-report-all-progress-when-a-whole-buffer.patch
# A new VM's date was off by what NTP had corrected (gounthar/xcpng-riscv64-stack#530)
Patch14: 0015-riscv-xen-send-Xen-its-own-time-with-dom0-s-date.patch
# A QEMU for one VM must not reach grants of other VMs (gounthar/xcpng-riscv64-stack#529)
Patch15: 0016-xen-gntdev-add-a-way-to-limit-a-file-descriptor.patch
# ... and must not make dom0 write to a page mapped read-only: Xen ends dom0 then
Patch16: 0017-xen-gntdev-don-t-write-to-read-only-grants.patch
# A checksum read up to 7 bytes too far, under Xen that can stop dom0
Patch17: 0018-riscv-csum-don-t-read-past-the-end-of-the-buffer.patch
# dom0 gets its memory back when a VM with a screen ends
Patch18: 0019-xen-balloon-take-memory-back-when-mapped-pages-are-f.patch
# An interrupt that is freed while its move to another CPU is pending stops the
# kernel. From the linux-riscv list, not merged yet
Patch19: 0020-irqchip-riscv-imsic-vector-lifetime.patch
# A VM with a sound card lost grant frames at each suspend and live move
Patch20: 0021-ALSA-virtio-unmap-the-buffers-of-a-stopped-device.patch
# The same for keyboard and mouse, SCSI and vsock: unmap their event buffers
Patch21: 0022-virtio-input-unmap-the-event-buffers.patch
Patch22: 0023-virtio-scsi-unmap-the-event-buffers.patch
Patch23: 0024-virtio-vsock-unmap-the-event-buffers.patch
# A busy host must not end a VM's sound
Patch24: 0025-ALSA-virtio-wait-longer-for-the-device.patch
# Faster suspend and resume, with a Xen that flushes once per group of pages
Patch25: 0026-xen-xlate_mmu-map-foreign-pages-in-groups.patch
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

Requires: %{name}-core = %{version}-%{release}
Provides: kernel-uname-r = %{uname}

%description
Linux 6.18 with the RISC-V Xen guest and dom0 support of the
linux-xen-riscv tree, configured for the dom0 of XCP-ng on RISC-V. Xen
loads it as the dom0 kernel. Experimental: for the XCP-ng on RISC-V work,
not for production.

This package has no files: it pulls in the current kernel.

# The kernel itself is in a package of its own, as in Fedora. dnf can only keep
# several releases of a package if the installed one is marked for that too, and
# releases up to 9 of %%{name} aren't: "dnf upgrade" would refuse the update.
%package core
Summary: Linux kernel for a Xen dom0 on riscv64 (experimental), the files
Requires(post): kmod
Provides: kernel-uname-r = %{uname}
# dnf then installs a new release next to the old ones, at most three. What
# keeps them from "dnf autoremove" is a service of xcpng-riscv64-dom0
Provides: installonlypkg(kernel)

%description core
The kernel and the modules of %{name}. Several releases can be installed
together, so that a host can go back to the one before.

%prep
%setup -q -n linux-xen-riscv64-%{rev}
%patch -P 0 -p1
%patch -P 1 -p1
%patch -P 2 -p1
%patch -P 3 -p1
%patch -P 4 -p1
%patch -P 5 -p1
%patch -P 6 -p1
%patch -P 7 -p1
%patch -P 8 -p1
%patch -P 9 -p1
%patch -P 10 -p1
%patch -P 11 -p1
%patch -P 12 -p1
%patch -P 13 -p1
%patch -P 14 -p1
%patch -P 15 -p1
%patch -P 16 -p1
%patch -P 17 -p1
%patch -P 18 -p1
%patch -P 19 -p1
%patch -P 20 -p1
%patch -P 21 -p1
%patch -P 22 -p1
%patch -P 23 -p1
%patch -P 24 -p1
%patch -P 25 -p1

%build
cp %{SOURCE1} .config
scripts/kconfig/merge_config.sh -m -O . .config %{SOURCE2} %{SOURCE3}
# The legacy PMU driver reads the cycle counter, which Xen keeps closed: perf
# would panic the kernel (gounthar/xcpng-riscv64-stack#377)
scripts/config --file .config -d RISCV_PMU_LEGACY \
  --set-str LOCALVERSION "-%{klocal}" -d LOCALVERSION_AUTO \
  -d DEBUG_INFO_DWARF5 -d DEBUG_INFO_DWARF4 -d DEBUG_INFO_DWARF_TOOLCHAIN_DEFAULT \
  -e DEBUG_INFO_NONE \
  -e INPUT_MISC -e INPUT_XEN_KBDDEV_FRONTEND
%{__make} olddefconfig
# olddefconfig drops an option whose dependencies are not met, silently
missing=$(grep -h "^CONFIG_" %{SOURCE2} %{SOURCE3} | grep -vxFf .config || :)
if grep -q '^CONFIG_RISCV_PMU_LEGACY=' .config; then echo "RISCV_PMU_LEGACY is still on" >&2; exit 1; fi
test -z "$missing" || { echo "options not applied: $missing" >&2; exit 1; }
test "$(%{__make} -s kernelrelease)" = "%{uname}"
%{make_build} Image.gz modules

%install
install -d -m 755 %{buildroot}/boot
install -m 644 arch/riscv/boot/Image.gz %{buildroot}/boot/vmlinuz-%{uname}
install -m 644 System.map %{buildroot}/boot/System.map-%{uname}
install -m 644 .config %{buildroot}/boot/config-%{uname}
touch %{buildroot}/boot/initrd-%{uname}.img
%{__make} INSTALL_MOD_PATH=%{buildroot} INSTALL_MOD_STRIP=1 DEPMOD=/bin/true modules_install
rm -f %{buildroot}/lib/modules/%{uname}/build %{buildroot}/lib/modules/%{uname}/source

%post core
/sbin/depmod -a %{uname}
# "rpm -U" removes the old kernel's initrd before %%posttrans can see it. The
# empty file says that this host starts with one. It is in /boot because the
# initrd goes there too: a mark in /var could be lost with /boot in order.
for i in /boot/initrd-*.img; do
  [ ! -e "$i" ] || : > /boot/initrd-%{uname}.img.new
  break
done

# /boot/vmlinuz-xcpng is the stable name that the boot setup reads
# (xen-efi-update, the boot script of the dom0 disk). No package can own it,
# since several releases are installed together. The last one installed gets it.
#
# A host that starts with an initrd needs one for this kernel. The installer
# and the K3 image make their own, so do nothing where there is none yet.
# Without its initrd, the new kernel doesn't take the link from a good one.
%posttrans core
n=/boot/initrd-%{uname}.img
initrd=
for i in "$n.new" /boot/initrd-*.img; do [ ! -e "$i" ] || initrd=1; done
if [ -n "$initrd" ]; then
  if command -v dracut >/dev/null && dracut -f "$n.new" %{uname} && [ -s "$n.new" ]; then
    mv -f "$n.new" "$n"
  else
    rm -f "$n.new"
    echo "%{name}: no new initrd. Run: dracut -f $n %{uname} && ln -sfn vmlinuz-%{uname} /boot/vmlinuz-xcpng, then xen-efi-update if the host has it" >&2
    l=$(readlink /boot/vmlinuz-xcpng) || l=
    if [ ! -e /boot/vmlinuz-xcpng ] || [ ! -s "/boot/initrd-${l#vmlinuz-}.img" ]; then
      %{pick_link}
    fi
    exit 0
  fi
fi
ln -sfn vmlinuz-%{uname} /boot/vmlinuz-xcpng

# Release 9 and older own the link, so it goes away with them: when one is
# removed or updated while a -core is installed, and when a host goes back to
# one and forward again without installing a -core.
%triggerpostun core -- %{name}
[ -e /boot/vmlinuz-xcpng ] || {
  %{pick_link}
}

%posttrans
[ -e /boot/vmlinuz-xcpng ] || {
  %{pick_link}
}

# When the kernel behind the link goes away, use the newest one left, or the
# newest one with an initrd if there are any
%postun core
# depmod's files belong to no package. A reinstall still has the kernel here.
[ -e /boot/vmlinuz-%{uname} ] || {
  rm -f /lib/modules/%{uname}/modules.*
  rmdir /lib/modules/%{uname} 2>/dev/null || :
}
[ -e /boot/vmlinuz-xcpng ] || {
  %{pick_link}
}

%files

%files core
/boot/vmlinuz-%{uname}
/boot/System.map-%{uname}
/boot/config-%{uname}
%ghost %attr(0600,root,root) /boot/initrd-%{uname}.img
/lib/modules/%{uname}

%changelog
* Sat Jan 02 2027 Bruno Verachten <gounthar@gmail.com> - 6.18.71-0.riscv64.20261231.git427dedb58.29
- Suspending and resuming a VM takes about half the time: dom0 maps the VM's
  memory in groups of 64 pages. This needs the Xen package of the same round,
  with an older one it works at the old speed

* Sat Jan 02 2027 Bruno Verachten <gounthar@gmail.com> - 6.18.71-0.riscv64.20261231.git427dedb58.28
- After a gap in a VM's sound, a busy host could end the sound for good by
  holding up the virtual sound card for a tenth of a second. The VM now waits
  for 10 seconds. This works for VMs that run this kernel

* Sat Jan 02 2027 Bruno Verachten <gounthar@gmail.com> - 6.18.71-0.riscv64.20261231.git427dedb58.27
- A VM with a virtual keyboard or mouse no longer loses 64 grants per device at
  each suspend and live move. SCSI and vsock devices lost 8 when removed
- The sound driver no longer uses its deleted queues when a resume has failed,
  or its freed parts when an event comes while the card is removed

* Fri Jan 01 2027 Bruno Verachten <gounthar@gmail.com> - 6.18.71-0.riscv64.20261231.git427dedb58.26
- A VM with a virtual sound card no longer loses grant frames at each suspend
  and live move. Its sound was gone after about 30 of them. This works for VMs
  that run this kernel, and needs the QEMU package of the same round
- Removing such a sound card while it plays no longer crashes the VM's kernel
- The five IMSIC patches of release 24 have their author's sign-offs in the
  source package

* Fri Jan 01 2027 Bruno Verachten <gounthar@gmail.com> - 6.18.71-0.riscv64.20261231.git427dedb58.25
- Suspending and resuming a VM is no longer slowed down by the change of
  release 22: dom0 still takes its memory back after a VM has ended, but it
  looks at most every two seconds instead of after each small step

* Thu Dec 31 2026 Bruno Verachten <gounthar@gmail.com> - 6.18.71-0.riscv64.20261231.git427dedb58.24
- An interrupt that is freed while it moves to another CPU no longer stops the
  kernel, on machines with an IMSIC such as the V100 (5 patches by Zhanpeng
  Zhang from the linux-riscv list, not merged in Linux yet)
- Lazy preemption instead of full: the pauses stay as short when a big VM is
  destroyed, and small random writes in dom0 lose a little less speed.
  preempt=full or preempt=none on the kernel's command line changes it
- Correction to release 20: a CPU of dom0 that hangs is not only logged.
  XCP-ng's settings turn that report into a panic, and the host restarts

* Thu Dec 31 2026 Bruno Verachten <gounthar@gmail.com> - 6.18.71-0.riscv64.20261231.git427dedb58.23
- Linux 6.18.71, the current stable release of 6.18. Until now this was 6.18.0
  without any of the later fixes. Our own commits and patches are the same

* Thu Dec 31 2026 Bruno Verachten <gounthar@gmail.com> - 6.18.0-0.riscv64.20261011.gite42e2d799.22
- dom0 gets its memory back at once after a VM whose memory it had mapped, for
  example one with a virtual screen, has ended. It took up to an hour before

* Wed Dec 30 2026 Bruno Verachten <gounthar@gmail.com> - 6.18.0-0.riscv64.20261011.gite42e2d799.21
- Network traffic can no longer stop dom0 by chance: a checksum read up to
  7 bytes past its data, also into a page that dom0 had given back to Xen

* Tue Dec 29 2026 Bruno Verachten <gounthar@gmail.com> - 6.18.0-0.riscv64.20261011.gite42e2d799.20
- Destroying a big VM no longer blocks a CPU of dom0: full preemption is on,
  and Linux can interrupt the long call to Xen. preempt=none on the kernel's
  command line goes back
- Report a CPU that hangs in the kernel (soft lockup detector, it only logs)
- Drivers for USB network cards (CDC, RNDIS, Realtek and ASIX), and for the
  screen of the V100's management controller (AST)

* Mon Dec 28 2026 Bruno Verachten <gounthar@gmail.com> - 6.18.0-0.riscv64.20261011.gite42e2d799.19
- A program with access to the grant device can no longer stop the host by
  making the kernel write to a page that is mapped read-only

* Sun Dec 27 2026 Bruno Verachten <gounthar@gmail.com> - 6.18.0-0.riscv64.20261011.gite42e2d799.18
- A program can limit its use of the grant device to one VM, so that a virtual
  device's QEMU cannot reach memory which other VMs share with dom0

* Sun Dec 27 2026 Bruno Verachten <gounthar@gmail.com> - 6.18.0-0.riscv64.20261011.gite42e2d799.17
- A new VM no longer starts with a wrong date on a host that has been up for
  long: the seconds that NTP had corrected were missing

* Sun Dec 27 2026 Bruno Verachten <gounthar@gmail.com> - 6.18.0-0.riscv64.20261011.gite42e2d799.16
- As a guest: use a virtual sound card, and other virtio devices that QEMU
  emulates in dom0. ALSA stopped playing when QEMU took a whole buffer at once

* Sat Dec 26 2026 Bruno Verachten <gounthar@gmail.com> - 6.18.0-0.riscv64.20261011.gite42e2d799.15
- Build FAT's character set and binfmt_misc in: a stock cloud image that starts
  with this kernel has no modules for it, and stopped in emergency mode

* Sat Dec 26 2026 Bruno Verachten <gounthar@gmail.com> - 6.18.0-0.riscv64.20261011.gite42e2d799.14
- As a guest: suspend, resume and migration (gounthar/xcpng-riscv64-stack#516)

* Fri Dec 25 2026 Bruno Verachten <gounthar@gmail.com> - 6.18.0-0.riscv64.20261011.gite42e2d799.13
- Build the driver for USB cameras as a module

* Thu Dec 24 2026 Bruno Verachten <gounthar@gmail.com> - 6.18.0-0.riscv64.20261011.gite42e2d799.12
- Fix two kernel panics when the grant table grows while some grants are free

* Wed Dec 23 2026 Bruno Verachten <gounthar@gmail.com> - 6.18.0-0.riscv64.20261011.gite42e2d799.11
- Put the +bN of a rebuild in the kernel's version too
- Keep the initrd with "rpm -U", and don't choose a kernel whose initrd failed
- Whenever the link has to be made again, prefer a kernel that has its initrd
- Restore /boot/vmlinuz-xcpng after going back to release 9 and forward again

* Wed Dec 23 2026 Bruno Verachten <gounthar@gmail.com> - 6.18.0-0.riscv64.20261011.gite42e2d799.10
- Put the package's release in the kernel's version, and move the kernel to
  a -core package of which dnf keeps the last three, so that an update no
  longer overwrites the running kernel
  (gounthar/xcpng-riscv64-stack#448)

* Wed Dec 23 2026 Bruno Verachten <gounthar@gmail.com> - 6.18.0-%{krel}.9
- Build the DesignWare PCIe platform driver: without it a V100 finds none
  of its PCIe devices, the root disk included
- Load xz-compressed firmware, as linux-firmware ships it: the E810 driver
  did not find its DDP package
  (gounthar/xcpng-riscv64-stack#437)
- Make the initrd again on hosts that start with one
  (gounthar/xcpng-riscv64-stack#187)

* Wed Dec 23 2026 Bruno Verachten <gounthar@gmail.com> - 6.18.0-0.riscv64.20261011.gite42e2d799.8
- Make the package usable as the dom0 kernel of a SpacemiT V100: DMA
  through swiotlb-xen, so a PCIe device can reach granted guest pages;
  NVMe built in (the root disk, with no initramfs); the Intel E810
  driver as a module, which takes its DDP package from linux-firmware
- Allocate the p2m nodes of a foreign mapping with the caller's gfp, so
  blkback no longer fails guest writes when dom0 is short of memory
- Read the date from Xen, and send dom0's to it. This needs a Xen that
  answers these calls; with an older one nothing changes
  (gounthar/xcpng-riscv64-stack#424)
- Don't lose an IPI that arrives while a guest handles a Xen event
  (gounthar/xcpng-riscv64-stack#397)
- Turn off the legacy PMU driver: perf stat -e cycles made the kernel panic
  (gounthar/xcpng-riscv64-stack#377)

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
