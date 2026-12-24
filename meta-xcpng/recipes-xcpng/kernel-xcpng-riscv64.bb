# Linux for the riscv64 dom0, from the RISC-V Linux tree (see the spec).
# Separate from kernel-xcpng (x86, 4.19). xenopsd-xc requires this one.
inherit srpm-intree
SPECFILE = "SPECS/kernel-xcpng-riscv64.spec"
