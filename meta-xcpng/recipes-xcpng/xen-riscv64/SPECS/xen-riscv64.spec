# riscv64 build of Xen and its tools from the RISC-V Xen tree, for
# meta-xcpng on AlmaLinux Kitten. Experimental.
#
# The tree is gitlab.com/gounthar/xen branch k3/tools-r41: d91a8641cd
# (olkur's riscv-next-upstreaming plus the K3 hypervisor fixes), with on
# top XCP-ng's xen.spec patch queue applied as commits, Baptiste Le Duc's
# RISC-V xenguest and xenctrl work, and the build fixes the tools need on
# RISC-V, then the V100 hardware-domain commits (PCI host bridges, MSIs
# and the grant table for a direct-mapped hwdom from the host DT), and
# the commit that pins a direct-mapped domain's vCPUs at creation, and
# the XSA-533 and XSA-541 fixes. The queue is already in the tarball; the
# patches below came later. Package names
# follow xen.spec, so that xapi's BuildRequires (xen-devel,
# xen-dom0-libs-devel, xen-ocaml-devel) resolve.

%global rev 8c1ccca63a
# First build: no debuginfo, find-debuginfo would also process the
# hypervisor image in /boot
%global debug_package %{nil}

Name:    xen
Version: 4.23.0
Release: 0.riscv64.20261217.12.git%{rev}%{?dist}
Summary: Xen hypervisor and tools (RISC-V port, experimental)
License: GPL-2.0-only AND LGPL-2.1-only AND MIT AND BSD-2-Clause
URL:     https://gitlab.com/gounthar/xen
Source0: xen-riscv64-%{rev}.tar.gz
Source1: xen-riscv64.config
# U-Boot legacy image header writer (mkimage is not in the build root)
Source2: mkuimage.py
# Upstream Xen has the same bug (checked on staging, 2026-12-22).
Patch0: pygrub-return-child-exit-code.patch
# A timer for guest kernels built without SBI v0.1, like Debian's
Patch1: 0001-xen-riscv-vsbi-implement-the-TIME-extension.patch
# The date for guests; dom0's kernel (.8 on) tells Xen the time
Patch2: 0002-xen-riscv-add-the-platform_op-hypercall.patch
Patch3: 0003-xen-riscv-give-domains-a-wallclock.patch
# Guests are told the MMU modes of the host, not sv57
Patch4: 0004-tools-xenguest-give-guests-the-host-mmu-type.patch
# A 27 MB initrd for a dom0less domain stopped Xen on the K3. Upstream
# staging has the same code (read on 2026-12-23).
Patch5: 0005-xen-riscv-map-over-page-tables-left-by-an-earlier-mapping.patch
# Three more bugs in the same code. Upstream has them too (staging
# 7a502cda36, read on 2026-12-24)
Patch6: 0006-xen-riscv-ignore-the-attribute-bits-in-pte_to_paddr.patch
Patch7: 0007-xen-riscv-don-t-run-past-the-range-when-a-page-table.patch
Patch8: 0008-xen-riscv-refuse-to-change-a-part-of-a-superpage.patch
# A guest that never traps could keep its physical CPU
Patch9: 0009-xen-riscv-handle-pending-softirqs-before-a-vCPU-firs.patch
# Removing a guest could stall while another domain still used its pages
Patch10: 0010-xen-riscv-make-progress-in-relinquish_memory.patch
# pygrub: read btrfs with LZO and zstd, like Fedora's images, and check the
# lengths read from the disk
Patch11: 0011-tools-libfsimage-build-the-btrfs-reader-with-LZO-sup.patch
Patch12: 0012-tools-libfsimage-bound-btrfs-LZO-output-by-the-buffe.patch
Patch13: 0013-tools-libfsimage-honour-the-offset-of-compressed-btr.patch
Patch14: 0014-tools-libfsimage-fix-reading-of-compressed-inline-bt.patch
Patch15: 0015-tools-libfsimage-add-zstd-support-to-the-btrfs-reade.patch
Patch16: 0016-tools-libfsimage-size-the-btrfs-inline-buffer-for-th.patch
Patch17: 0017-tools-libfsimage-check-btrfs-lengths-read-from-the-i.patch
Patch18: 0018-tools-libfsimage-check-every-btrfs-tree-block-that-i.patch
# pygrub: two failures on valid grub.cfg files, then the default entry of a
# grub.cfg that uses blscfg, like Fedora's
Patch19: 0019-tools-pygrub-fix-two-failures-on-valid-grub2-configu.patch
Patch20: 0020-tools-pygrub-read-the-default-boot-loader-entry-with.patch
# libfsimage: a disk cut off inside a file, and very large plain extents
Patch21: 0021-tools-libfsimage-report-a-short-read-of-a-btrfs-exte.patch
Patch22: 0022-tools-libfsimage-read-only-the-needed-part-of-plain-.patch
# libfsimage: the btrfs plugin did not load with our LDFLAGS
Patch23: 0023-tools-libfsimage-load-the-btrfs-plugin-when-LDFLAGS-.patch
# ... and ended pygrub at some damaged disks
Patch24: 0024-tools-libfsimage-give-btrfs-the-functions-it-needs-f.patch
# pygrub: ended when it could not read the first partition
Patch25: 0025-tools-pygrub-go-on-when-the-first-partition-can-t-be.patch
Patch26: 0026-tools-pygrub-let-list-entries-fail-when-no-partition.patch
# guests did not see the vector crypto extensions of the host
Patch27: 0027-xen-riscv-tell-guests-about-the-vector-crypto-extens.patch
# Xen stopped a guest when its physical CPU had no free interrupt file left
Patch28: 0028-xen-riscv-inject-an-access-fault-when-a-device-rejec.patch
Patch29: 0029-xen-riscv-let-vCPUs-share-the-h-w-guest-interrupt-fi.patch
ExclusiveArch: riscv64

BuildRequires: gcc
BuildRequires: make
BuildRequires: bison
BuildRequires: flex
BuildRequires: perl-interpreter
BuildRequires: python3-devel
BuildRequires: python3-setuptools
BuildRequires: libuuid-devel
BuildRequires: zlib-devel
BuildRequires: ncurses-devel
BuildRequires: yajl-devel
BuildRequires: json-c-devel
BuildRequires: libempserver-devel
BuildRequires: libfdt-devel
BuildRequires: iasl
BuildRequires: bzip2-devel
BuildRequires: xz-devel
BuildRequires: lzo-devel
BuildRequires: libzstd-devel
BuildRequires: lz4-devel
BuildRequires: ocaml
BuildRequires: ocaml-findlib
BuildRequires: ocaml-compiler-libs
BuildRequires: systemd-devel
# libfsimage btrfs support (queue patch) includes the headers of libblkid
BuildRequires: libblkid-devel
# libfsimage reads ext2/3/4 through libext2fs (the ext2fs-lib plugin), as
# xen.spec does on x86. Without it Xen falls back to its own ext2 reader,
# which takes group descriptors as 32 bytes and so loses every inode past
# group 0 on an ext4 with the 64bit feature: pygrub then finds no
# grub.cfg on the Debian and Ubuntu riscv64 cloud images.
BuildRequires: e2fsprogs-devel

%description
The Xen hypervisor and its dom0 tools, built for riscv64 from the RISC-V
Xen tree. Experimental: for the XCP-ng on RISC-V work, not for production.

%package hypervisor
Summary: Xen hypervisor image (riscv64)
%description hypervisor
The Xen hypervisor image for riscv64.

%package devel
Summary: Xen public headers
%description devel
Public headers of the Xen hypervisor interface.

%package dom0-libs
Summary: Xen dom0 libraries
Provides: xen-libs = %{version}-%{release}
%description dom0-libs
Shared libraries used by the dom0 toolstack (libxenctrl, libxenguest,
libxenstore, libxenlight and the others).

%package dom0-libs-devel
Summary: Development files for the Xen dom0 libraries
Requires: xen-dom0-libs = %{version}-%{release}
Requires: xen-devel = %{version}-%{release}
Provides: xen-libs-devel = %{version}-%{release}
%description dom0-libs-devel
Headers, unversioned links and pkg-config files for the Xen dom0 libraries.

%package ocaml-libs
Summary: Runtime parts of the Xen OCaml bindings
Requires: xen-dom0-libs = %{version}-%{release}
%description ocaml-libs
Shared stubs of the OCaml bindings to the Xen libraries.

%package ocaml-devel
Summary: OCaml bindings to the Xen libraries
Requires: xen-ocaml-libs = %{version}-%{release}
%description ocaml-devel
OCaml bindings to the Xen libraries (xenctrl, xenstore, eventchn, mmap...).

%package tools
Summary: Xen dom0 tools
Requires: xen-dom0-libs = %{version}-%{release}
Provides: xen-dom0-tools = %{version}-%{release}
# xapi-core requires oxenstored; this package ships /usr/sbin/oxenstored
Provides: oxenstored = %{version}-%{release}
%description tools
Dom0 tools: xl, xenstored, xenconsoled, xenguest and the rest.

%prep
%setup -q -n xen-riscv64-%{rev}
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
%patch -P 26 -p1
%patch -P 27 -p1
%patch -P 28 -p1
%patch -P 29 -p1

%build
export XEN_TARGET_ARCH=riscv64
export PYTHON=%{__python3}
# --with-xenstored=xenstored: the default the upstream units launch
# (launch-xenstore, XENSTORED in /etc/sysconfig/xencommons). Not
# oxenstored, as on x86: it always binds to domain 0, but our dom0 is
# domain 1, so it exits with "evtchn bind_interdomain failed". The C
# xenstored looks its own domain up (gounthar/xcpng-riscv64-stack#376).
# oxenstored is still built and shipped.
%configure --enable-ocamltools \
           --enable-systemd \
           --with-xenstored=xenstored \
           --disable-seabios \
           --disable-stubdom \
           --disable-docs \
           --disable-qemu-traditional \
           --with-system-qemu=%{_libdir}/xen/bin/qemu-system-i386 \
           --with-system-ipxe=%{_datadir}/ipxe/ipxe.bin \
           --with-system-ovmf=%{_datadir}/edk2/OVMF.fd \
           IASL=%{_bindir}/iasl
%{make_build} build-tools
# The hypervisor is built with its own flags, as in xen.spec
unset CFLAGS
unset LDFLAGS
mkdir xen/build-rv64
cp %{SOURCE1} xen/build-rv64/.config
# Native builds run xen/include/Makefile's public-header checks
# (headers*.chk), which cross builds skip. RISC-V's public headers do not
# pass them yet (callback.h: unknown type xen_callback_t, not defined in
# arch-riscv.h). A compile arch other than the target skips the checks,
# as in a cross build; its only other effect is the HOSTCC default.
# The real fix belongs in the RISC-V public headers.
%{make_build} -C xen O=build-rv64 XEN_COMPILE_ARCH=riscv64-pkg olddefconfig
%{make_build} -C xen O=build-rv64 XEN_COMPILE_ARCH=riscv64-pkg build

%install
export XEN_TARGET_ARCH=riscv64
%{make_build} DESTDIR=%{buildroot} install-tools
install -D -m 644 xen/build-rv64/xen %{buildroot}/boot/xen-%{version}-%{release}
# U-Boot's bootm starts Xen from a legacy uImage. The boot script names the
# stable /boot/xen.uimg, so an upgrade only moves this symlink, as xen.spec
# does with /boot/xen.gz on x86. kernel_noload: bootm runs Xen where the boot
# script loaded it (the board's ${kernel_addr_r}), so one image fits every board.
python3 %{SOURCE2} --noload -n "Xen %{version} %{rev}" \
    xen/build-rv64/xen %{buildroot}/boot/xen-%{version}-%{release}.uimg
ln -s xen-%{version}-%{release}.uimg %{buildroot}/boot/xen.uimg
# Stable name for the flat image too: an EFI loader that takes the flat
# binary (the V100's) names /boot/xen and keeps working across upgrades.
ln -s xen-%{version}-%{release} %{buildroot}/boot/xen
# As xen.spec does (%exclude): do not ship Xen's own OCaml xenstore and
# xenbus libraries. They shadow the xs-opam xenstore that xapi builds
# against (dune: Library "xenstore.unix" not found). oxenstored is a
# native executable and has them linked in.
rm -rf %{buildroot}%{_libdir}/ocaml/xenstore %{buildroot}%{_libdir}/ocaml/xenbus
# libfsimage skips a plugin that does not load, without a message: load each
# one here, as it does (1 is RTLD_LAZY)
for f in %{buildroot}%{_libdir}/xenfsimage/*/fsimage.so; do
    LD_LIBRARY_PATH=%{buildroot}%{_libdir} python3 -c \
        'import ctypes, sys; ctypes.CDLL(sys.argv[1], mode=1).fsi_init_plugin' "$f"
done
# Split the installed tree by pattern; everything not claimed goes to -tools
cd %{buildroot}
find . \( -type f -o -type l \) | sed 's|^\.||' | sort > %{_builddir}/all.files
grep -E '^/usr/include/xen/' %{_builddir}/all.files > %{_builddir}/devel.files || :
grep -E '^%{_libdir}/lib[^/]*\.so\.' %{_builddir}/all.files > %{_builddir}/dom0-libs.files || :
grep -E '^%{_libdir}/lib[^/]*\.(so|a)$|^%{_libdir}/pkgconfig/|^/usr/include/[^/]+\.h$|^/usr/include/xen(store|ctrl|guest)?[-_/]' %{_builddir}/all.files \
    | grep -vE '^/usr/include/xen/' > %{_builddir}/dom0-libs-devel.files || :
# ocamlfind installs each C stub (dll*_stubs.so) in its library's own
# directory, not in a shared stublibs/
grep -E '^%{_libdir}/ocaml/.*/dll[^/]*\.so$' %{_builddir}/all.files > %{_builddir}/ocaml-libs.files || :
grep -E '^%{_libdir}/ocaml/' %{_builddir}/all.files | grep -vE '/dll[^/]*\.so$' > %{_builddir}/ocaml-devel.files || :
cat %{_builddir}/devel.files %{_builddir}/dom0-libs.files %{_builddir}/dom0-libs-devel.files \
    %{_builddir}/ocaml-libs.files %{_builddir}/ocaml-devel.files \
    | sort | comm -23 %{_builddir}/all.files - \
    | grep -vE '^/boot/|^%{python3_sitearch}/' > %{_builddir}/tools.files
# Empty directories install-tools creates (/var/lib/xen for the libxl
# lock file, /var/log/xen...): not matched by the file lists above
find . -type d -empty | sed 's|^\.||' | grep -vE '^/boot' | sed 's|^|%%dir |' >> %{_builddir}/tools.files
# libfsimage loads its plugins from one directory per filesystem. Own the
# directories, or an upgrade that renames one leaves the old one behind.
find .%{_libdir}/xenfsimage -type d | sed 's|^\.|%%dir |' >> %{_builddir}/tools.files
# Settings the admin edits. xen.spec marks most of them %%config; noreplace,
# so that an upgrade does not switch a running host back to the defaults.
for f in %{_sysconfdir}/sysconfig/xencommons %{_sysconfdir}/sysconfig/xendomains \
         %{_sysconfdir}/xen/xl.conf %{_sysconfdir}/xen/oxenstored.conf; do
    grep -qxF "$f" %{_builddir}/tools.files || { echo "$f is not installed"; exit 1; }
    sed -i "s|^$f\$|%%config(noreplace) $f|" %{_builddir}/tools.files
done

%files hypervisor
/boot/xen-%{version}-%{release}
/boot/xen-%{version}-%{release}.uimg
/boot/xen.uimg
/boot/xen

%files devel -f %{_builddir}/devel.files
%files dom0-libs -f %{_builddir}/dom0-libs.files
%files dom0-libs-devel -f %{_builddir}/dom0-libs-devel.files
%files ocaml-libs -f %{_builddir}/ocaml-libs.files
%files ocaml-devel -f %{_builddir}/ocaml-devel.files
%files tools -f %{_builddir}/tools.files
# Claimed by glob: byte-compiled .pyc files are added after %%install
%{python3_sitearch}/*

%changelog
* Fri Dec 25 2026 Bruno Verachten <gounthar@gmail.com> - 4.23.0-0.riscv64.20261217.12.git8c1ccca63a
- Let vCPUs share the interrupt files of a physical CPU. The K3 has 6 per CPU
  for guests, and Xen stopped the guest that needed a 7th
- Raise an access fault in the guest when a device rejects an access, instead
  of stopping the guest

* Thu Dec 24 2026 Bruno Verachten <gounthar@gmail.com> - 4.23.0-0.riscv64.20261217.11.git8c1ccca63a
- pygrub goes on with the next partition when it can't open the first one
- pygrub no longer ends with code 127 at a btrfs file system that has a wrong
  fsid or needs two disks
  (gounthar/xcpng-riscv64-stack#483)
- Guests see the vector crypto extensions of the host, and AES, SHA-2 and GCM
  get much faster in them (gounthar/xcpng-riscv64-stack#484)

* Thu Dec 24 2026 Bruno Verachten <gounthar@gmail.com> - 4.23.0-0.riscv64.20261217.10.git8c1ccca63a
- Remove a stopped guest without starting again from the first page each time
- pygrub reads btrfs file systems with LZO and zstd compression, and checks
  the lengths it reads from the disk (gounthar/xcpng-riscv64-stack#415)
- pygrub finds the default entry of Fedora's boot loader configuration, and
  accepts two more forms of grub.cfg (gounthar/xcpng-riscv64-stack#419)
- xen-tools needs lzo: remove it from excludepkgs in /etc/dnf/dnf.conf if it
  is there

* Thu Dec 24 2026 Bruno Verachten <gounthar@gmail.com> - 4.23.0-0.riscv64.20261217.9.git8c1ccca63a
- Fix three bugs in the code that changes Xen's page tables: wrong address for
  a non-cacheable mapping, a walk past the end of the range when a table is
  missing, and a superpage changed when only a part was asked for (gounthar/xcpng-riscv64-stack#468)
- Handle pending softirqs before a vCPU runs for the first time: a guest that
  never traps kept its physical CPU (gounthar/xcpng-riscv64-stack#476)

* Thu Dec 24 2026 Bruno Verachten <gounthar@gmail.com> - 4.23.0-0.riscv64.20261217.8.git8c1ccca63a
- Map over page tables left by an earlier mapping: Xen stopped at boot with
  some initrd sizes (gounthar/xcpng-riscv64-stack#464)

* Wed Dec 23 2026 Bruno Verachten <gounthar@gmail.com> - 4.23.0-0.riscv64.20261217.7.git8c1ccca63a
- Keep a domain's start time when its time offset is set while it runs
  (gounthar/xcpng-riscv64-stack#455)

* Wed Dec 23 2026 Bruno Verachten <gounthar@gmail.com> - 4.23.0-0.riscv64.20261217.6.git8c1ccca63a
- Don't store a date in the year 2554 when dom0 sends its uptime as the date,
  before it reads a clock (gounthar/xcpng-riscv64-stack#455)

* Wed Dec 23 2026 Bruno Verachten <gounthar@gmail.com> - 4.23.0-0.riscv64.20261217.5.git8c1ccca63a
- Offer guests the SBI TIME extension: Debian's stock kernel has no other
  timer and stopped early in boot (gounthar/xcpng-riscv64-stack#411)
- Give guests the date, set by dom0 with XENPF_settime64
  (gounthar/xcpng-riscv64-stack#424)
- xenguest: tell guests the MMU type of the host instead of sv57
  (gounthar/xcpng-riscv64-stack#449)

* Tue Dec 22 2026 Bruno Verachten <gounthar@gmail.com> - 4.23.0-0.riscv64.20261217.4.git8c1ccca63a
- xen-tools: mark xencommons, xendomains, xl.conf and oxenstored.conf
  %%config(noreplace), so that an upgrade keeps local edits
  (gounthar/xcpng-riscv64-stack#412)
- xen-tools: own the libfsimage plugin directories
  (gounthar/xcpng-riscv64-stack#417)

* Tue Dec 22 2026 Bruno Verachten <gounthar@gmail.com> - 4.23.0-0.riscv64.20261217.3.git8c1ccca63a
- pygrub: return the unprivileged child's exit code, so that a disk with
  nothing to boot gives pygrub's own error message
  (gounthar/xcpng-riscv64-stack#420)

* Sun Dec 20 2026 Bruno Verachten <gounthar@gmail.com> - 4.23.0-0.riscv64.20261217.2.git8c1ccca63a
- BuildRequires e2fsprogs-devel, so libfsimage builds its ext2fs-lib
  plugin, as xen.spec does on x86: Xen's own ext2 reader cannot read an
  ext4 with the 64bit feature, and pygrub could not boot the Debian 13 or
  Ubuntu 26.04 riscv64 cloud images (gounthar/xcpng-riscv64-stack#376)

* Thu Dec 17 2026 Bruno Verachten <gounthar@gmail.com> - 4.23.0-0.riscv64.20261217.1.git8c1ccca63a
- Move to k3/tools-r41: k3/tools-r32 plus two security fixes
- XSA-533 / CVE-2026-119785: xen-9pfsd no longer copies overlapping data on
  write
- XSA-541 on RISC-V: refuse a grant unmap at an address that does not hold
  that grant

* Sun Dec 13 2026 Bruno Verachten <gounthar@gmail.com> - 4.23.0-0.riscv64.20261207.6.git080cf848a3
- Release build: drop CONFIG_DEBUG and CONFIG_DEBUG_LOCKS from
  xen-riscv64.config; also turn off SELF_TESTS, VERBOSE_DEBUG, DEVICE_TREE_DEBUG,
  DEVICE_TREE_DUMP, SCRUB_DEBUG and XMEM_POOL_POISON, which CONFIG_EXPERT keeps
  selectable; FRAME_POINTER and DEBUG_INFO stay on for backtraces
  (gounthar/xcpng-riscv64-stack#358)

* Fri Dec 11 2026 Bruno Verachten <gounthar@gmail.com>
- Bump the release: the first rebuild with the +bN autorev suffix
  sorts below the round-34 build, which had none

* Mon Dec 07 2026 Bruno Verachten <gounthar@gmail.com> - 4.23.0-0.riscv64.20261207.4.git080cf848a3
- Pin a direct-mapped domain's vCPUs at creation (k3/tools-r32 =
  434d236014 plus that commit). Without dom0_vcpus_pin on the command
  line, the scheduler moved the K3 hardware domain's vCPU 0 to another
  CPU, the IMSIC code refused it ("a direct-mapped domain needs vCPU N
  on CPU N") and the hardware domain crashed. Touches xen/ only.

* Mon Dec 07 2026 Bruno Verachten <gounthar@gmail.com> - 4.23.0-0.riscv64.20261207.3.git434d236014
- Replace the hypervisor config with the one the K3 and V100 hardware
  domains boot with (riscv64_defconfig plus DEBUG, GRANT_TABLE and
  STATIC_MEMORY, after olddefconfig on this tree). The old one predated
  several Kconfig changes and left STATIC_MEMORY off, so Xen panicked in
  early FDT parsing on the V100: both boards build the hardware domain
  from a domU1 node with xen,static-mem.

* Mon Dec 07 2026 Bruno Verachten <gounthar@gmail.com> - 4.23.0-0.riscv64.20261207.2.git434d236014
- Add the six V100 hardware-domain commits: PCI host bridges and PCI
  MSIs for a direct-mapped hardware domain built from the host DT, its
  grant table on Xen's text, dom0_vcpus_pin when the hardware domain is
  not dom0, ns16550 reg-offset, and nothing mapped behind a bridge kept
  with xen,passthrough. Hypervisor only, the tools are unchanged
- Ship /boot/xen, a stable symlink to the flat hypervisor image

* Mon Dec 07 2026 Bruno Verachten <gounthar@gmail.com> - 4.23.0-0.riscv64.20261207.1.gitc14f93aa8d
- Rebase on d91a8641cd, 14 K3 hypervisor commits past
  4d8f4fb8e9: vSBI HSM HART_STOP, HART_STATUS and HART_SUSPEND,
  vcpu_show_execution_state(), map_mmio_regions(), RAM counted in
  total_pages, and Smaia/Smstateen hidden from guests
- libxl and xenguest copy riscv,cboz-block-size into toolstack guests'
  cpu nodes, as they already did for Zicbom

* Sun Dec 06 2026 Bruno Verachten <gounthar@gmail.com> - 4.23.0-0.riscv64.20261206.3.gitcd9a25c553
- Rebase on merge/k3-next 4d8f4fb8e9: the hypervisor gains the K3 fixes
  that branch carries, among them the lazy remote fence.i
- Tools unchanged except init-dom0less, which RISC-V does not build

* Sun Dec 06 2026 Bruno Verachten <gounthar@gmail.com> - 4.23.0-0.riscv64.20261206.2.git339f50689e
- libxl creates, watches and removes a local QEMU's device-model node
  under the toolstack's own domain, where QEMU now writes its state,
  instead of domain 0, so xl no longer waits on a node QEMU never writes
  on a dom0less host (part of gounthar/xcpng-riscv64-stack#340)
- configure --with-system-qemu pointing at the qemu-riscv64 package's
  %{_libdir}/xen/bin/qemu-system-i386, as XCP-ng's x86 xen.spec does;
  without it libxl looked for the device model under /usr/local
  (gounthar/xcpng-riscv64-stack#340)

* Sun Dec 06 2026 Bruno Verachten <gounthar@gmail.com> - 4.23.0-0.riscv64.20261206.1.gitfffc9a256c
- libxl defaults an unnamed device backend to the toolstack's own domain
  instead of domain 0, and compares backends with that domid when it
  decides whether a backend is local, so a phy: disk works under xl on a
  dom0less host (gounthar/xcpng-riscv64-stack#251)
- toolstack guests get riscv,cbom-block-size in their cpu nodes
  (gounthar/xcpng-riscv64-stack#330)

* Sat Dec 05 2026 Bruno Verachten <gounthar@gmail.com> - 4.23.0-0.riscv64.20261205.2.gitc25fc963fa
- libxl gives guest xenstore nodes to the toolstack's own domain instead
  of domain 0, so xl create on a dom0less host no longer logs "xenstore
  set permissions failed" and the guest can read its cpu nodes
  (gounthar/xcpng-riscv64-stack#251)

* Sat Dec 05 2026 Bruno Verachten <gounthar@gmail.com> - 4.23.0-0.riscv64.20261205.1.git4299236f97
- xen-init-dom0 writes /tool/xenstored/domid and /tool/xenconsoled/domid
  when the control domain is not domain 0, so xl create on a dom0less
  host (the K3, control domain 1) gives the guest console and xenstore
  pages to the right domain (gounthar/xcpng-riscv64-stack#245)

* Fri Dec 04 2026 Bruno Verachten <gounthar@gmail.com> - 4.23.0-0.riscv64.20261204.1.gita9d2047c8e
- xenguest copies the guest "riscv,isa" from the toolstack domain's cpu
  node instead of a fixed rv64imafdc_ssaia, so XAPI guests get V and the
  other extensions Xen hands out (gounthar/xcpng-riscv64#301)

* Tue Dec 01 2026 Bruno Verachten <gounthar@gmail.com> - 4.23.0-0.riscv64.20261201.4.git77ace39be0
- xenguest gives RISC-V guests the host's timebase frequency instead of
  QEMU's 10 MHz, so guest clocks run at the right rate on the K3
  (gounthar/xcpng-riscv64#278)

* Tue Dec 01 2026 Bruno Verachten <gounthar@gmail.com> - 4.23.0-0.riscv64.20261201.3.git9b98333111
- xenctrl OCaml stub rounds the RISC-V P2M pool size up to the MiB,
  so xapi can start a VM a second time

* Tue Dec 01 2026 Bruno Verachten <gounthar@gmail.com> - 4.23.0-0.riscv64.20261201.2.gitf023a7c304
- RISC-V public header defines GUEST_RAM_BASE, so libxenguest
  initialises the guest RAM base (xenguest aborted in meminit)

* Tue Dec 01 2026 Bruno Verachten <gounthar@gmail.com> - 4.23.0-0.riscv64.20261201.git9fe69edc63
- Toolstack-built RISC-V guests: Xen pause, vCPU context and domain
  teardown; libxenguest sets the boot vCPU (pc, hart ID, device tree)

* Mon Nov 30 2026 Bruno Verachten <gounthar@gmail.com> - 4.23.0-0.riscv64.20261130.gitb305b3e7d2
- xen-init-dom0 sets up the control domain Xen reports, not domain 0
  (on the K3 the dom0less hardware/control domain is domid 1)
- xenctrl OCaml bindings: add domain_get_capabilities

* Mon Nov 30 2026 Bruno Verachten <gounthar@gmail.com> - 4.23.0-0.riscv64.20261130.git83bc08b23d
- Rebase on olkur riscv-next-upstreaming (Xen 4.23) with the K3
  hardware-domain commits
- Carry XCP-ng's xen.spec patch queue, as commits in the source tree
- xenguest builds RISC-V guests and takes the event channel IRQ from
  Xen's device tree node instead of a fixed 16
- RISC-V in the xenctrl OCaml bindings

* Mon Nov 09 2026 Bruno Verachten <gounthar@gmail.com> - 4.18.0-0.riscv64.20261109.git8bed907f9c
- Clear sscratch at boot and on secondary hart entry: Xen no longer hangs
  on its first trap under UEFI firmware that leaves it non-zero
- dom0 gets the PCI host bridge (ECAM and windows mapped 1:1, INTx through
  the vAPLIC) instead of having it removed from its device tree
- PCI MSIs reach dom0: its IMSIC files sit at their machine addresses
- NR_CPUS raised from 8 to 128, for hosts with more harts (hart IDs up to
  0x7f)

* Fri Nov 06 2026 Bruno Verachten <gounthar@gmail.com> - 4.18.0-0.riscv64.20261106.git006837b8b6
- XSA-500, XSA-505 and XSA-523 fixes
- vmap_to_mfn() walks the page table: Xen no longer crashes when a
  guest is destroyed

* Sat Oct 17 2026 Bruno Verachten <gounthar@gmail.com> - 4.18.0-0.riscv64.20261017.git8fcce53948
- Leave PCI host bridges out of dom0's device tree: dom0 no longer probes
  an ECAM window Xen does not map, so the boot script need not delete the
  node first

* Mon Oct 12 2026 Bruno Verachten <gounthar@gmail.com> - 4.18.0-0.riscv64.20261011.2.gitd10435186e
- Ship Xen as a kernel_noload uImage: no load address baked in, the boot
  script picks it from the board's U-Boot environment

* Sun Oct 11 2026 Bruno Verachten <gounthar@gmail.com> - 4.18.0-0.riscv64.20261011.1.gitd10435186e
- Ship Xen as a U-Boot legacy image and a stable /boot/xen.uimg symlink,
  for a U-Boot boot script on the dom0 disk

* Sun Oct 11 2026 Bruno Verachten <gounthar@gmail.com> - 4.18.0-0.riscv64.20261011.gitd10435186e
- Xen MRs !4-!7: guest SBI SRST, HSM, IPI and RFENCE; a dead domain is really
  destroyed; a vCPU executing wfi blocks; vstimecmp is context-switched and a
  blocked Sstc guest is woken

* Sun Oct 04 2026 Bruno Verachten <gounthar@gmail.com> - 4.18.0-0.riscv64.20261004.git0ef4cdf884
- this_cpu_ptr() uses the per-CPU offset (grant-table panic under network load)

* Sun Oct 04 2026 Bruno Verachten <gounthar@gmail.com> - 4.18.0-0.riscv64.20261003.git9ede04b70e
- Default to the C xenstored, which notifies systemd
- Package the empty directories install-tools creates (/var/lib/xen)

* Sat Oct 03 2026 Bruno Verachten <gounthar@gmail.com> - 4.18.0-0.riscv64.20261003.git9ede04b70e
- First riscv64 build from the RISC-V Xen tree (experimental)
