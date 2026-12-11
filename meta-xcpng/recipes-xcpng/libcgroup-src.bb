# libcgroup from EPEL 10 source RPM (libcgroup-3.0-10.el10_2.src.rpm), built for
# riscv64: EPEL has no riscv64 build, Kitten does not ship it, and sm requires
# libcgroup-tools (cgclassify). x86 XCP-ng 9.0 takes the AlmaLinux altarch
# rebuild from its base repo. One change to the spec: BuildRequires
# systemd-units -> systemd (the bridge resolves package names, not virtuals).
inherit srpm-intree
SRPM_NAME = "libcgroup"
PACKAGES = ""
