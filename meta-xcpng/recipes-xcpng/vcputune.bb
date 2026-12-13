# vcputune from the XCP-ng RPM repository (xcp-ng-rpms/vcputune, ffc5bd7), built
# unchanged for riscv64: one noarch Python script, host-cpu-tune.
# Built for x86 parity only; keep it out of the release set until these are fixed:
# - "set" writes dom0_max_vcpus through xen-cmdline and reports success, but the
#   riscv64 Xen has no dom0_max_vcpus option (only Arm declares one): dom0 gets
#   its vCPU count from the device-tree "cpus" property, so nothing changes.
# - "set N xpin" masks guests to pCPUs N and up, while riscv64 Xen pins every
#   direct-mapped dom0 vCPU i to pCPU i, so guests would share pCPUs with dom0.
# - "show" runs "xl vcpu-list 0" and fails where dom0 is not domid 0 (the K3).
# - xen-cmdline only edits hosts booted by a U-Boot boot.scr, not FIT images.
inherit srpm-intree
