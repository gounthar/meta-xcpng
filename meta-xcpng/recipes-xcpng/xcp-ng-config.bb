# xcp-ng-config (dnf repo file, journald, sshd and stunnel settings) from
# the XCP-ng RPM repository (xcp-ng-rpms/xcp-ng-config), with one riscv64
# change: xcp-ng.repo points at the gounthar/xcpng-riscv64-rpms rounds
# (gounthar/xcp-ng-config, branch riscv64/master). The spec sits at the top
# of that repository, not under SPECS/, and has no sources.
inherit srpm-intree
SPECFILE = "xcp-ng-config.spec"
