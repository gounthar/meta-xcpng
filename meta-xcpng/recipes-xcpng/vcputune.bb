# vcputune from the XCP-ng RPM repository (xcp-ng-rpms/vcputune, ffc5bd7), built
# unchanged for riscv64: one noarch Python script, host-cpu-tune.
# Built for x86 parity only; keep it out of the release set until these are fixed:
# - "set" adds dom0_max_vcpus through xen-cmdline, which the riscv64 Xen ignores
#   (only Arm declares that option; dom0 takes its vCPU count from the
#   device-tree "cpus" property). It also always removes dom0_vcpus_pin from the
#   Xen command line and clears the host guest_VCPUs_params mask, even with
#   "nopin", so on a boot.scr host it does change the next boot.
# - "set N xpin" masks guests to pCPUs N and up, while riscv64 Xen pins every
#   direct-mapped dom0 vCPU i to pCPU i, so guests would share pCPUs with dom0.
# - "show" runs "xl vcpu-list 0" and fails where dom0 is not domid 0 (the K3).
# - The spec puts "Requires: python3-xcp-libs" after %description, so the RPM
#   requires only /usr/bin/python3 and the script fails to import xcp.* on a
#   host without python3-xcp-libs.
# - xen-cmdline only edits hosts booted by a U-Boot boot.scr, not FIT images.
inherit srpm-intree
