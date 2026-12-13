# vcputune from the XCP-ng RPM repository (xcp-ng-rpms/vcputune, ffc5bd7), built
# unchanged for riscv64: one noarch Python script, host-cpu-tune.
# It sets dom0_max_vcpus through /opt/xensource/libexec/xen-cmdline, which on
# riscv64 handles hosts booted by a U-Boot boot.scr (/boot/xen-cmdline.txt);
# on a host booted from a FIT image with no boot.scr it cannot change anything.
inherit srpm-intree
