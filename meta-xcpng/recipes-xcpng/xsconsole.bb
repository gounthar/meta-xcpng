# xsconsole from xcp-ng-rpms/xsconsole (27b2a17) plus the patches of our fork,
# branch riscv64/kitten: names from the device tree when there is no SMBIOS,
# NVMe disks in the list of storage controllers, a new screen when the
# terminal changes size, and faults found by trying every action of the menu. Pure Python. No other recipe build-depends on it, so
# its Requires (ipmitool, python3-pam, pciutils, dmidecode, ncurses,
# glibc-langpack-en) come from Kitten at install time.
# xsconsole.service shows it on tty1, so on the screen: on a board that is used
# over its serial port, log in and run xsconsole.
inherit srpm-intree
