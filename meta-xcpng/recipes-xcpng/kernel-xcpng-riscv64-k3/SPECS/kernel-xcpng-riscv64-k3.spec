# Linux for a Xen dom0 on boards with the SpacemiT K3: the vendor's 6.18.3 tree
# (tag k3-br-v1.0.10) merged with Linux 6.18.71, plus the RISC-V Xen support and our fixes. The tree is
# branch k3/dom0-1231 of gounthar/linux-xen-riscv, which has every patch but
# the ones below as a commit.
#
# kernel-xcpng-riscv64 has no drivers for this board. The config is the one that
# the lab's K3 dom0 runs, with its drivers built in, plus the options that a
# server expects (Source2, the same file as in kernel-xcpng-riscv64).

%global rev 5c186f7793f4
%global krel 0.k3.20261231.git%{rev}
%global pkgrel 26
# The package's release, with the +bN of a rebuild, so that any two builds have
# their own files and can be installed together
%global klocal %{krel}.%{pkgrel}%{?autorev}.riscv64
%global uname %{version}-%{klocal}
%global debug_package %{nil}
# The same tools in %%build and %%install: Kconfig runs again when they change
%global newer_binutils export PATH=/opt/rh/gcc-toolset-15/root/usr/bin:$PATH

# Point /boot/vmlinuz-xcpng to the newest kernel that has an initrd, or to the
# newest one if none has any. For the scriptlets that can't just take their own.
%global pick_link k= i= \
for f in $(ls /boot | grep '^vmlinuz-[0-9.]*-0\\.k3\\.' | sort -V); do \
  k=$f \
  [ ! -s "/boot/initrd-${f#vmlinuz-}.img" ] || i=$f \
done \
k=${i:-$k} \
if [ -n "$k" ]; then ln -sfn "$k" /boot/vmlinuz-xcpng; else rm -f /boot/vmlinuz-xcpng; fi

Name:    kernel-xcpng-riscv64-k3
Version: 6.18.71
Release: %{krel}.%{pkgrel}%{?dist}
Summary: Linux kernel for a Xen dom0 on the SpacemiT K3 (experimental)
License: GPL-2.0-only
URL:     https://github.com/gounthar/linux-xen-riscv/tree/k3/dom0-1231
Source0: linux-xen-riscv64-k3-%{rev}.tar.gz
Source1: kernel-xcpng-riscv64-k3.config
Source2: kernel-xcpng-riscv64-server.config

# The kernel could panic when the grant table grew while some grants were free
Patch0:  0001-xen-grants-fix-the-free-list-when-growing-the-table.patch
# For a guest that uses this kernel: the same two patches as in kernel-xcpng-riscv64
Patch1:  0002-riscv-xen-let-a-guest-suspend.patch
Patch2:  0003-riscv-xen-resume-in-another-domain.patch
# A VM's virtual sound card (gounthar/xcpng-riscv64-stack#529)
Patch3:  0004-ALSA-virtio-report-all-progress-when-a-whole-buffer.patch
Patch4:  0005-riscv-let-a-Xen-guest-use-virtio-devices-through-gra.patch
# A new VM's date was off by what NTP had corrected (gounthar/xcpng-riscv64-stack#530)
Patch5:  0006-riscv-xen-send-Xen-its-own-time-with-dom0-s-date.patch
# A QEMU for one VM must not reach grants of other VMs (gounthar/xcpng-riscv64-stack#529)
Patch6:  0007-xen-gntdev-add-a-way-to-limit-a-file-descriptor.patch
# ... and must not make dom0 write to a page mapped read-only: Xen ends dom0 then
Patch7:  0008-xen-gntdev-don-t-write-to-read-only-grants.patch
# The video codec: a new resolution, and a hung decode (#444, #445)
Patch8:  0009-media-spacemit-vpu_k3-mark-the-last-buffer-before-a-.patch
Patch9:  0010-media-spacemit-vpu_k3-schedule-waiting-sessions-when.patch
Patch10:  0011-media-spacemit-vpu_k3-don-t-wait-forever-for-a-hung-.patch
Patch11:  0012-media-spacemit-vpu_k3-take-a-hung-session-off-the-co.patch
# a close waited 60 s for a hung codec
Patch13:  0014-media-spacemit-vpu_k3-close-a-hung-session-after-3-s.patch
# no endless wait when the codec powers up, and errors from probe
Patch14:  0015-media-spacemit-vpu_k3-don-t-wait-forever-when-the-co.patch
Patch15:  0016-media-spacemit-vpu_k3-report-errors-from-probe.patch
# an unbind of the codec hung, used freed memory, or crashed with an open file
Patch16:  0017-media-spacemit-vpu_k3-don-t-hang-when-the-driver-is-.patch
Patch17:  0018-soc-spacemit-k3-pm_domain-don-t-use-freed-memory-at-.patch
Patch18:  0019-media-spacemit-vpu_k3-don-t-offer-to-unbind-the-driv.patch
Patch19:  0020-soc-spacemit-k3-pm_domain-protect-the-list-of-device.patch
# A checksum read up to 7 bytes too far, under Xen that can stop dom0
Patch20:  0021-riscv-csum-don-t-read-past-the-end-of-the-buffer.patch
# dom0 gets its memory back when a VM with a screen ends
Patch21: 0022-xen-balloon-take-memory-back-when-mapped-pages-are-f.patch
# Another device could find the K3's power domain "not to be switched" for a moment
Patch22: 0023-soc-spacemit-k3-pm_domain-set-the-level-before-the-d.patch
# An interrupt that is freed while it moves to another CPU could crash dom0
# (gounthar/xcpng-riscv64-stack#556)
Patch23: 0024-irqchip-riscv-imsic-vector-lifetime.patch
ExclusiveArch: riscv64

BuildRequires: gcc
# Its assembler knows the vector crypto extensions, which binutils 2.41 lacks
BuildRequires: gcc-toolset-15-binutils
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
# the modules are compressed with it
BuildRequires: zstd
BuildRequires: diffutils
BuildRequires: findutils

Requires: %{name}-core = %{version}-%{release}
# xcp-ng-deps requires the generic kernel by name. On a K3 this is the kernel.
# No version here, and no kernel-uname-r in this package (-core has it): dnf
# compares such versions, and would take this package, which has the highest, on
# every new host when a repository has both.
Provides: kernel-xcpng-riscv64
# Up to release 9 the generic kernel has no -core and owns /boot/vmlinuz-xcpng.
# Not in our -core: there it would match the line above and refuse this package
Conflicts: kernel-xcpng-riscv64 < 6.18.0-0.riscv64.20261011.gite42e2d799.10

%description
Linux 6.18 from SpacemiT's tree with the RISC-V Xen dom0 support, for boards
with the K3, such as the Banana Pi BPI-SM10. Xen loads it as the dom0 kernel.
Experimental: for the XCP-ng on RISC-V work, not for production.

This package has no files: it pulls in the current kernel.

# The kernel itself is in a package of its own, as in kernel-xcpng-riscv64
%package core
Summary: Linux kernel for a Xen dom0 on the SpacemiT K3 (experimental), the files
Requires(post): kmod
Provides: kernel-uname-r = %{uname}
# dnf then installs a new release next to the old ones, at most three. What
# keeps them from "dnf autoremove" is a service of xcpng-riscv64-dom0
Provides: installonlypkg(kernel)
# Both move the link /boot/vmlinuz-xcpng to their own kernel
Conflicts: kernel-xcpng-riscv64-core

%description core
The kernel and the modules of %{name}. Several releases can be installed
together, so that a host can go back to the one before.

%prep
%setup -q -n linux-xen-riscv64-k3-%{rev}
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

%build
%{newer_binutils}
cp %{SOURCE1} .config
# The options that a server needs, but only those that are off: the lab host
# starts with an initrd that has no modules, so what is built in stays built in
grep '^CONFIG_' %{SOURCE2} | while IFS= read -r o; do
  grep -q "^${o%%%%=*}=" .config || printf '%%s\n' "$o"
done > server.config
scripts/kconfig/merge_config.sh -m -O . .config server.config
scripts/config --file .config -d RISCV_PMU_LEGACY \
  --set-str LOCALVERSION "-%{klocal}" -d LOCALVERSION_AUTO \
  -e DEBUG_INFO_NONE
%{__make} olddefconfig
# olddefconfig drops an option whose dependencies are not met, silently. Leave
# out what depends on the compiler and what we change above.
missing=$(grep -h '^CONFIG_' %{SOURCE1} server.config | \
  grep -vE '^CONFIG_(LOCALVERSION|RISCV_PMU_LEGACY|DEBUG_INFO|CC_|GCC_|CLANG_|AS_|LD_|LLD_|RUSTC_|PAHOLE_)' | \
  grep -vxFf .config || :)
test -z "$missing" || { echo "options not applied: $missing" >&2; exit 1; }
if grep -q '^CONFIG_RISCV_PMU_LEGACY=' .config; then echo "RISCV_PMU_LEGACY is still on" >&2; exit 1; fi
test "$(%{__make} -s kernelrelease)" = "%{uname}"
%{make_build} Image.gz modules dtbs

%install
%{newer_binutils}
install -d -m 755 %{buildroot}/boot
install -m 644 arch/riscv/boot/Image.gz %{buildroot}/boot/vmlinuz-%{uname}
install -m 644 System.map %{buildroot}/boot/System.map-%{uname}
install -m 644 .config %{buildroot}/boot/config-%{uname}
touch %{buildroot}/boot/initrd-%{uname}.img
%{__make} INSTALL_MOD_PATH=%{buildroot} INSTALL_MOD_STRIP=1 DEPMOD=/bin/true modules_install
# The boards' device trees, for the dtb= line of xen-efi.cfg
install -d -m 755 %{buildroot}/lib/modules/%{uname}/dtb/spacemit
install -m 644 arch/riscv/boot/dts/spacemit/k3[-_]*.dtb %{buildroot}/lib/modules/%{uname}/dtb/spacemit/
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
* Thu Dec 31 2026 Bruno Verachten <gounthar@gmail.com> - 6.18.71-0.k3.20261231.git5c186f7793f4.26
- Fix a crash when an interrupt is freed while it is moving to another CPU
- Suspend and resume a VM faster: take memory back at most every 2 s

* Thu Dec 31 2026 Bruno Verachten <gounthar@gmail.com> - 6.18.71-0.k3.20261231.git5c186f7793f4.25
- Linux 6.18.71 instead of 6.18.3, merged into the board vendor's tree
- The options BT_BNEP and BT_HIDP are modules, as this version requires

* Thu Dec 31 2026 Bruno Verachten <gounthar@gmail.com> - 6.18.3-0.k3.20261225.gitc3471ddafd4d.24
- Lazy preemption instead of full: the pauses stay as short when a big VM is
  destroyed. preempt=full or preempt=none on the kernel's command line changes it
- Set the level of a device before it is in the list of its power domain, so
  that switching the domain on for another device can't be skipped
- Correction to release 20: a CPU of dom0 that hangs is not only logged.
  XCP-ng's settings turn that report into a panic, and the host restarts
- There is no release 23 of this kernel. The number follows the server kernel

* Thu Dec 31 2026 Bruno Verachten <gounthar@gmail.com> - 6.18.3-0.k3.20261225.gitc3471ddafd4d.22
- dom0 gets its memory back at once after a VM whose memory it had mapped, for
  example one with a virtual screen, has ended. It took up to an hour before

* Wed Dec 30 2026 Bruno Verachten <gounthar@gmail.com> - 6.18.3-0.k3.20261225.gitc3471ddafd4d.21
- Network traffic can no longer stop dom0 by chance: a checksum read up to
  7 bytes past its data, also into a page that dom0 had given back to Xen

* Tue Dec 29 2026 Bruno Verachten <gounthar@gmail.com> - 6.18.3-0.k3.20261225.gitc3471ddafd4d.20
- Destroying a big VM no longer blocks a CPU of dom0: full preemption is on,
  and Linux can interrupt the long call to Xen. preempt=voluntary on the kernel's
  command line goes back
- Report a CPU that hangs in the kernel (soft lockup detector, it only logs)

* Tue Dec 29 2026 Bruno Verachten <gounthar@gmail.com> - 6.18.3-0.k3.20261225.gitc3471ddafd4d.19
- The video codec: its driver can't be unbound by hand any more, that hung or
  crashed the host
- The K3's power domains: don't use freed memory when a driver goes away
  or while another device in the domain uses it

* Tue Dec 29 2026 Bruno Verachten <gounthar@gmail.com> - 6.18.3-0.k3.20261225.gitc3471ddafd4d.18
- The video codec: no endless wait when it powers up, and probe reports errors
- Drop the switch that fakes a hang

* Tue Dec 29 2026 Bruno Verachten <gounthar@gmail.com> - 6.18.3-0.k3.20261225.gitc3471ddafd4d.17
- Closing a hung video decoder takes 3 seconds, not 60

* Tue Dec 29 2026 Bruno Verachten <gounthar@gmail.com> - 6.18.3-0.k3.20261225.gitc3471ddafd4d.16
- Trial of the fixes for the video codec, with a switch that fakes a hang

* Tue Dec 29 2026 Bruno Verachten <gounthar@gmail.com> - 6.18.3-0.k3.20261225.gitc3471ddafd4d.15
- Build the RISC-V vector code for AES, GHASH, SM3, SM4, ChaCha and SHA-2, with
  the assembler of gcc-toolset-15. EL10's own can't build it

* Mon Dec 28 2026 Bruno Verachten <gounthar@gmail.com> - 6.18.3-0.k3.20261225.gitc3471ddafd4d.14
- A program with access to the grant device can no longer stop the host by
  making the kernel write to a page that is mapped read-only

* Sun Dec 27 2026 Bruno Verachten <gounthar@gmail.com> - 6.18.3-0.k3.20261225.gitc3471ddafd4d.13
- A program can limit its use of the grant device to one VM, so that a virtual
  device's QEMU cannot reach memory which other VMs share with dom0

* Sun Dec 27 2026 Bruno Verachten <gounthar@gmail.com> - 6.18.3-0.k3.20261225.gitc3471ddafd4d.12
- A new VM no longer starts with a wrong date on a host that has been up for
  long: the seconds that NTP had corrected were missing

* Sun Dec 27 2026 Bruno Verachten <gounthar@gmail.com> - 6.18.3-0.k3.20261225.gitc3471ddafd4d.11
- As a guest: use a virtual sound card, and other virtio devices that QEMU
  emulates in dom0. ALSA stopped playing when QEMU took a whole buffer at once

* Sat Dec 26 2026 Bruno Verachten <gounthar@gmail.com> - 6.18.3-0.k3.20261225.gitc3471ddafd4d.10
- Build FAT's character set and binfmt_misc in: a stock cloud image that starts
  with this kernel has no modules for it, and stopped in emergency mode
- Correction for release 9: don't suspend or migrate a guest that has a device
  of the host. Xen refuses one with a hardware interrupt, but only after the
  guest has stopped

* Sat Dec 26 2026 Bruno Verachten <gounthar@gmail.com> - 6.18.3-0.k3.20261225.gitc3471ddafd4d.9
- As a guest without a device of the host: suspend, resume and migration, as
  kernel-xcpng-riscv64 has them since release 14. Xen refuses to save a guest
  that was given a device

* Fri Dec 25 2026 Bruno Verachten <gounthar@gmail.com> - 6.18.3-0.k3.20261225.gitc3471ddafd4d.8
- Ship the device trees of four more K3 boards, whose file names start with
  "k3-": the DeepComputing DC-ROMA III (FML13V05), the Firefly AIBOX-K3, the
  K3 Pico-ITX and the K3 AI-Book

* Fri Dec 25 2026 Bruno Verachten <gounthar@gmail.com> - 6.18.3-0.k3.20261225.gitc3471ddafd4d.7
- Video decoder and encoder: a missing or damaged firmware file gives an error
  when streaming starts or at the first picture, where it waited forever. Also
  correct how buffers that the driver refuses are given back, the watchdog after
  a format change, and the lifetime of a firmware that is being loaded

* Fri Dec 25 2026 Bruno Verachten <gounthar@gmail.com> - 6.18.3-0.k3.20261225.git10b5446dfa1c.6
- Video decoder and encoder: correct how sessions are added to and removed from
  two of the driver's lists, how its watchdog stops, and what a new STREAMON
  does after an error

* Thu Dec 24 2026 Bruno Verachten <gounthar@gmail.com> - 6.18.3-0.k3.20261224.gitb368e059fcaa.5
- Really don't take the place of the generic kernel on new hosts: only the -core
  package provides kernel-uname-r
- Check that the build keeps every option of the board's config
- Fix two kernel panics when the grant table grows while some grants are free
- Load firmware files packed with xz, as AlmaLinux ships them
  (gounthar/xcpng-riscv64-stack#472)
- Video decoder and encoder: check the length of SEI user data, and clean up
  when open or the start of a stream fails

* Thu Dec 24 2026 Bruno Verachten <gounthar@gmail.com> - 6.18.3-0.k3.20261224.git0a7ef90d3356.4
- Don't take the place of the generic kernel on new hosts: provide its name
  without a version
- Conflict with releases 9 and older of the generic kernel too
- Video decoder: report the right line length for an odd width
  (gounthar/xcpng-riscv64-stack#461)
- Video decoder: VP8 and VP9 work with ffmpeg
  (gounthar/xcpng-riscv64-stack#471)
- Video decoder: don't return the hidden frames of VP8
  (gounthar/xcpng-riscv64-stack#479)
- Video decoder and encoder: check the number of ROI regions, lock the ROI and
  QP lists, don't let the filled length of a buffer wrap
- Video decoder and encoder: check the buffer index in qbuf, always take the
  lock again after a wait
- Video decoder and encoder: don't follow a pointer from a program, empty the
  buffer list if streamon fails, lock all private ioctls, free the right
  pointer after a stream error

* Thu Dec 24 2026 Bruno Verachten <gounthar@gmail.com> - 6.18.3-0.k3.20261223.git0a38ef582099.3
- Take the later fixes of these scripts too: the mark is in /boot next to the
  initrd, and a kernel with an initrd is always preferred

* Wed Dec 23 2026 Bruno Verachten <gounthar@gmail.com> - 6.18.3-0.k3.20261223.git0a38ef582099.2
- Take the install scripts of kernel-xcpng-riscv64 release 11

* Wed Dec 23 2026 Bruno Verachten <gounthar@gmail.com> - 6.18.3-0.k3.20261223.git0a38ef582099.1
- First package (gounthar/xcpng-riscv64-stack#460)
