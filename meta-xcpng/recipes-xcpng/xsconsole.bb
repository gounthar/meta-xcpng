# xsconsole from the XCP-ng RPM repository (xcp-ng-rpms/xsconsole, 27b2a17), built
# unchanged for riscv64: pure Python. No other recipe build-depends on it, so
# its Requires (ipmitool, python3-pam, pciutils, dmidecode, ncurses,
# glibc-langpack-en) come from Kitten at install time.
# Untested on a riscv64 dom0: xsconsole.service runs agetty on tty1, which may
# not be the console a riscv64 dom0 uses (hvc0 or serial), and its hardware
# page reads dmidecode, which has no SMBIOS to read on device-tree firmware.
inherit srpm-intree
