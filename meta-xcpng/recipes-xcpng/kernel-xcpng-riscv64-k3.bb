# Linux for a Xen dom0 on boards with the SpacemiT K3, from the vendor's tree
# plus the RISC-V Xen work (see the spec). kernel-xcpng-riscv64 lacks the
# drivers that these boards need.
inherit srpm-intree
SPECFILE = "SPECS/kernel-xcpng-riscv64-k3.spec"
