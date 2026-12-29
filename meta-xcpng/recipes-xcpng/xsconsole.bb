# xsconsole from xcp-ng-rpms/xsconsole (27b2a17) plus the patches of our fork,
# branch riscv64/kitten: names from the device tree when there is no SMBIOS,
# NVMe disks in the list of storage controllers, and a new screen when the
# terminal changes size. Pure Python. No other recipe build-depends on it, so
# its Requires (ipmitool, python3-pam, pciutils, dmidecode, ncurses,
# glibc-langpack-en) come from Kitten at install time.
inherit srpm-intree
