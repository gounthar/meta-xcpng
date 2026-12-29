# xen-bugtool, for the bug report entries of xsconsole. From xcp-ng-rpms
# (ydi/9) plus our fork: packages that Kitten lacks are only recommended.
# Needs three packages at run time that nothing else here pulls in. Our package
# repository has to carry them: hdparm and iproute-tc from Kitten's BaseOS,
# python3-defusedxml from EPEL 10. EPEL has no riscv64 tree, but this package is
# noarch.
inherit srpm-intree
