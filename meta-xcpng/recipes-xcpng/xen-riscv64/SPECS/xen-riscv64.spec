# riscv64 build of Xen and its tools from the RISC-V Xen tree, for
# meta-xcpng on AlmaLinux Kitten. Experimental.
#
# The tree is gitlab.com/gounthar/xen branch pkg/xen-24: olkur's
# riscv-next-upstreaming at the base of stack/k3-next, that stack (the K3
# and V100 fixes, XCP-ng's xen.spec queue, Baptiste Le Duc's xenguest and
# xenctrl work, save and restore of guests), and the pygrub and libfsimage
# fixes that were patches of this package. Package names follow xen.spec,
# so that xapi's BuildRequires (xen-devel, xen-dom0-libs-devel,
# xen-ocaml-devel) resolve.

%global rev 167abec908
# First build: no debuginfo, find-debuginfo would also process the
# hypervisor image in /boot
%global debug_package %{nil}

Name:    xen
Version: 4.23.0
Release: 0.riscv64.20261230.28.git%{rev}%{?dist}
Summary: Xen hypervisor and tools (RISC-V port, experimental)
License: GPL-2.0-only AND LGPL-2.1-only AND MIT AND BSD-2-Clause
URL:     https://gitlab.com/gounthar/xen
Source0: xen-riscv64-%{rev}.tar.gz
Source1: xen-riscv64.config
# U-Boot legacy image header writer (mkimage is not in the build root)
Source2: mkuimage.py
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
# xenguest asks Xen for the values in a guest's device tree. An older Xen
# doesn't answer, and then no guest starts
Requires: xen-hypervisor >= %{version}-%{release}
Requires: xen-dom0-libs = %{version}-%{release}
Provides: xen-dom0-tools = %{version}-%{release}
# An older xenopsd ignores platform:sound, but xenguest would describe the
# sound card to the VM, which then hangs: nobody serves it
Conflicts: xenopsd-xc < 26.4.0-0.riscv64.20261006.49
# xapi-core requires oxenstored; this package ships /usr/sbin/oxenstored
Provides: oxenstored = %{version}-%{release}
%description tools
Dom0 tools: xl, xenstored, xenconsoled, xenguest and the rest.

%prep
%autosetup -p1 -n xen-riscv64-%{rev}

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
* Wed Dec 30 2026 Bruno Verachten <gounthar@gmail.com> - 4.23.0-0.riscv64.20261230.28
- Memory of a VM: write a new page table before the entry that points to it, and
  don't read past the end of a table when it is freed
- Two fixes from Xen's staging branch: an atomic compare and exchange with a
  negative old value didn't store the new one but reported success, and an
  exchange of a negative 8 or 16-bit value changed the bytes beside it

* Tue Dec 29 2026 Bruno Verachten <gounthar@gmail.com> - 4.23.0-0.riscv64.20261229.24
- The early boot messages of a VM with a stock kernel reach Xen's log, with
  earlycon=sbi for the VM and guest_loglvl=all for Xen
- Don't stop a VM that uses an old firmware call which Xen doesn't have
- Programs in a VM can read the clock with rdtime, also with Linux before 6.16

* Mon Dec 28 2026 Bruno Verachten <gounthar@gmail.com> - 4.23.0-0.riscv64.20261228.23
- Don't stop the host when a VM ends that has mapped memory shared through
  grants. Root in a VM could do that with the kernel's own grant devices
- Don't stop a domain, or the host when it is dom0, for a write to a page that
  is mapped read-only: its kernel gets a fault for the write
- xen-tools conflicts with an xenopsd-xc that doesn't know the virtual sound card

* Mon Dec 28 2026 Bruno Verachten <gounthar@gmail.com> - 4.23.0-0.riscv64.20261228.22
- xenguest describes a virtual sound card to a VM that has platform:sound=true
- libxengnttab keeps the grant device of a QEMU that is limited to one VM, but
  only for that VM's grants. This needs dom0 kernel k3 release 13 or server
  release 18; with older kernels the device is closed, as before
- A VM's date is no longer up to a second off at its start, and doesn't move when
  the VM is suspended and resumed. Restart the host after the update

* Sun Dec 27 2026 Bruno Verachten <gounthar@gmail.com> - 4.23.0-0.riscv64.20261227.21
- Don't crash a VM that calls an SBI base extension function that Xen doesn't
  know. A VM with a SpacemiT kernel crashed at its start when it had fewer vCPUs
  than its maximum, and later when one of its vCPUs went offline

* Sun Dec 27 2026 Bruno Verachten <gounthar@gmail.com> - 4.23.0-0.riscv64.20261227.20
- Keep a VM's platform:timeoffset when it is resumed or migrated. Without it,
  the date of a VM with such an offset and no NTP was wrong afterwards. Restart
  such a VM once after this update, before you suspend or migrate it: if an
  older release has resumed or migrated it, its date jumps forward by the offset
- Missing from the entry of release 19: Xen maps and copies a large initrd in
  chunks

* Sat Dec 26 2026 Bruno Verachten <gounthar@gmail.com> - 4.23.0-0.riscv64.20261226.19
- CONFIG_IOREQ_SERVER=y: a program in dom0 can emulate virtio-mmio devices for a
  VM, and xl describes them to the guest. A VM without such a device is unchanged
- Don't stop when an interrupt is withdrawn before Xen takes it
- Free the pages of a VM that had such a device, so that it goes away completely

* Sat Dec 26 2026 Bruno Verachten <gounthar@gmail.com> - 4.23.0-0.riscv64.20261226.18
- Run fence.i when a vCPU moves to another CPU. A guest could go on with old
  instructions after it had changed its code: rarely, a Linux VM stopped right
  after "Ticket spinlock: enabled", early in its start

* Sat Dec 26 2026 Bruno Verachten <gounthar@gmail.com> - 4.23.0-0.riscv64.20261226.17
- CONFIG_PDX_OFFSET_COMPRESSION=y: Xen starts on machines with memory banks that
  are terabytes apart, such as SpacemiT's V100

* Sat Dec 26 2026 Bruno Verachten <gounthar@gmail.com> - 4.23.0-0.riscv64.20261226.16
- Guests see their interrupt controller (IMSIC and APLIC), so that they can
  send interrupts between their vCPUs without a call into Xen. Update Xen and
  xen-tools together, then restart the host. Until the restart, no VM starts,
  also not one that is only restarted
- The two date patches are in the tree now

* Sat Dec 26 2026 Bruno Verachten <gounthar@gmail.com> - 4.23.0-0.riscv64.20261226.14
- Move to the tree of branch pkg/save-restore, which has the patches of this
  package, except parts of the two for the date: keep those here. New: guests can be suspended, resumed and migrated. It
  needs a guest kernel with suspend support and an emu-manager in dom0.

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
