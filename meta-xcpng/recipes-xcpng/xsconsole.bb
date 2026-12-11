# xsconsole from the XCP-ng RPM repository (xcp-ng-rpms/xsconsole), built
# unchanged for riscv64: pure Python. No other recipe build-depends on it, so
# its Requires (ipmitool, python3-pam, pciutils, dmidecode, ncurses,
# glibc-langpack-en) come from Kitten at install time.
inherit srpm-intree
