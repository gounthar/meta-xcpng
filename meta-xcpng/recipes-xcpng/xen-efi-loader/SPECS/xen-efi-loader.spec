# UEFI loader that starts Xen on riscv64, and the script that keeps the EFI
# partition in step with the installed Xen and dom0 kernel.
# build-rpm.sh makes the two source archives.
%global debug_package %{nil}
%global dtc 1.7.2
Name:           xen-efi-loader
Version:        1.0.0
Release:        10%{?dist}
Summary:        Start Xen on riscv64 from UEFI firmware
# libfdt is dual licensed, GPL-2.0-or-later OR BSD-2-Clause
License:        MIT AND BSD-2-Clause
URL:            https://github.com/gounthar/xcpng-riscv64-stack
Source0:        %{name}-%{version}.tar.gz
Source1:        dtc-%{dtc}.tar.gz
ExclusiveArch:  riscv64
BuildRequires:  gcc
BuildRequires:  binutils
BuildRequires:  make
Requires:       bash coreutils diffutils dosfstools gawk util-linux
Provides:       bundled(libfdt) = %{dtc}

%description
Xen for riscv64 has no EFI entry point and GRUB cannot start it. This
small EFI program loads Xen, the dom0 kernel and its initrd from the EFI
partition and starts Xen.

%prep
%setup -q -a 1

%build
# Freestanding code: the distribution's hardening flags don't apply
%make_build LIBFDT=dtc-%{dtc}/libfdt

%install
install -D -m 644 xen-efi-loader.efi %{buildroot}%{_datadir}/%{name}/xen-efi-loader.efi
install -D -m 644 rpm/xen-efi.cfg.in %{buildroot}%{_datadir}/%{name}/xen-efi.cfg.in
install -D -m 755 rpm/xen-efi-update %{buildroot}%{_sbindir}/xen-efi-update
install -d -m 755 %{buildroot}%{_sharedstatedir}/%{name}

%check
# The loader ignores a setting it doesn't know, and Xen then refuses to start
for k in $(sed -n 's/^\([a-z0-9_]*\)=.*/\1/p' rpm/xen-efi.cfg.in); do
  grep -qaw -- "$k" xen-efi-loader.efi || { echo "the loader has no setting $k" >&2; exit 1; }
done

# Runs once at the end of a transaction that installed a file in one of
# these, so after the kernel package has made its initrd. They must be
# directories: a prefix such as /boot/vmlinuz never matches. A failure must
# not fail the update: the old files stay and the message says so.
%transfiletriggerin -- /boot %{_datadir}/%{name}
%{_sbindir}/xen-efi-update || :

# Removing the kernel in use moves the link to another one: follow it
%transfiletriggerpostun -- /boot
%{_sbindir}/xen-efi-update || :

%files
%dir %{_datadir}/%{name}
%{_datadir}/%{name}/xen-efi-loader.efi
%{_datadir}/%{name}/xen-efi.cfg.in
%{_sbindir}/xen-efi-update
%dir %{_sharedstatedir}/%{name}
%ghost %attr(644,root,root) %{_sharedstatedir}/%{name}/set.sha256

%changelog
* Fri Jan 01 2027 Bruno Verachten <gounthar@gmail.com> - 1.0.0-10
- Hand the firmware's SMBIOS tables to dom0, in the device tree. For firmware
  without them, make a small set with the name of the firmware and the board

* Wed Dec 30 2026 Bruno Verachten <gounthar@gmail.com> - 1.0.0-9
- xen-efi-update: a power cut while it makes its NEW directories for the first
  time could leave damage that fsck didn't repair, and no update worked then

* Sat Dec 26 2026 Bruno Verachten <gounthar@gmail.com> - 1.0.0-8
- domu_cpus and domu2_cpus are decimal numbers now, as the installer writes them;
  hex needs 0x. On a host with 16 vCPUs for dom0, it got 22
- Name the setting when its value is refused

* Fri Dec 25 2026 Bruno Verachten <gounthar@gmail.com> - 1.0.0-7
- offer_installed: an installer medium can start the installed XCP-ng

* Fri Dec 25 2026 Bruno Verachten <gounthar@gmail.com> - 1.0.0-6
- Take the settings of the board from boards/NAME.cfg, NAME from "model" or
  "compatible" in its device tree
- domu_static_mem2= and domu_mem2=: a second range of static memory for dom0
- On a machine that isn't supported, say what is missing

* Thu Dec 24 2026 Bruno Verachten <gounthar@gmail.com> - 1.0.0-5
- Don't replace a good *.old with a damaged Xen, kernel or initrd
  (gounthar/xcpng-riscv64-stack#467)
- load_max=: load below an address and still give Xen all the RAM

* Thu Dec 24 2026 Bruno Verachten <gounthar@gmail.com> - 1.0.0-4
- Keep the board's Ethernet addresses when the device tree comes from a file (gounthar/xcpng-riscv64-stack#463)
- Replace a mixed *.old at the next run, and never delete it

* Wed Dec 23 2026 Bruno Verachten <gounthar@gmail.com> - 1.0.0-3
- Keep the Xen, kernel and initrd that the host last started: press p in the
  loader to start them
- xen-efi-update survives a power cut at any point, and repairs the partition
  at its next run

* Wed Dec 23 2026 Bruno Verachten <gounthar@gmail.com> - 1.0.0-2
- xen-efi-update --list and --kernel: go back to an older installed kernel
  (gounthar/xcpng-riscv64-stack#448)

* Wed Dec 23 2026 Bruno Verachten <gounthar@gmail.com> - 1.0.0-1
- First package (gounthar/xcpng-riscv64-stack#187)
