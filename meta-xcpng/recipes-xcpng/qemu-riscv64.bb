# QEMU for riscv64 dom0: a Xen PV backend (xenfb console), and in qemu-xenpvh
# a second one with virtio devices for a VM. From
# Julian Vetter's Arm branch of XCP-ng's QEMU (see the spec).
inherit srpm-intree
SRPM_NAME = "qemu"
SPECFILE = "SPECS/qemu-riscv64.spec"
PACKAGES = ""
RDEPENDS:qemu = "xen-dom0-libs"
