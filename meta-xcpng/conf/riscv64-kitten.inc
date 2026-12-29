# riscv64 on an AlmaLinux Kitten base, through the dnf-bridge riscv64 bridge.
#
# Not pulled in automatically: add this line to build/conf/local.conf
# after setting MACHINE = "riscv64":
#
#   require conf/riscv64-kitten.inc
#
# Break Kitten-bridge runtime cycles
RDEPENDS:rpm-libs:remove = "rpm-plugin-audit"
RDEPENDS:rpm-libs:remove = "rpm-plugin-syslog"
RDEPENDS:almalinux-kitten-release:remove = "almalinux-kitten-repos"
RPROVIDES:systemd:remove = "virtual/group_dialout_"
RPROVIDES:systemd:remove = "virtual/group_tty_"
# xcp-ng-build-env, riscv64/kitten branch (riscv64 platform, Kitten Dockerfile, --layer-repo)
SRC_URI:pn-build-env = "git://github.com/gounthar/xcp-ng-build-env.git;protocol=https;branch=riscv64/kitten"
SRCREV:pn-build-env = "40f55a064a0a1cbe3f4708ae87896b520f7f2e29"
# build the build-env images from the layer RPMs, not the live repos (build-env.bb)
BUILD_ENV_PACKAGES:pn-build-env = "riscv64-kitten.packages"
# riscv64: yajl from our in-tree yajl-src (Kitten has no riscv64 yajl binary)
PREFERRED_PROVIDER_rpm/yajl = "yajl-src"
PREFERRED_PROVIDER_rpm/yajl-devel = "yajl-src"
# Kitten bridge cycle cmake <-> cmake-data (hit building yajl-src)
RDEPENDS:cmake-data:remove = "cmake"
# riscv64: Xen from the RISC-V tree (xen-riscv64 recipe) for the names xapi needs
PREFERRED_PROVIDER_rpm/xen-devel = "xen-riscv64"
PREFERRED_PROVIDER_rpm/xen-dom0-libs = "xen-riscv64"
PREFERRED_PROVIDER_rpm/xen-dom0-libs-devel = "xen-riscv64"
PREFERRED_PROVIDER_rpm/xen-ocaml-libs = "xen-riscv64"
PREFERRED_PROVIDER_rpm/xen-ocaml-devel = "xen-riscv64"
PREFERRED_PROVIDER_rpm/xen-hypervisor = "xen-riscv64"
# riscv64: xxhash from our in-tree xxhash-src (EPEL has no riscv64)
PREFERRED_PROVIDER_rpm/xxhash = "xxhash-src"
PREFERRED_PROVIDER_rpm/xxhash-libs = "xxhash-src"
PREFERRED_PROVIDER_rpm/xxhash-devel = "xxhash-src"
# riscv64: nbd from our in-tree nbd-src (EPEL has no riscv64; xapi runs nbd-client)
PREFERRED_PROVIDER_rpm/nbd = "nbd-src"
PREFERRED_RPROVIDER_nbd = "nbd-src"
# riscv64: jemalloc from our in-tree jemalloc-src (EPEL has no riscv64);
# xapi.service preloads /usr/lib64/libjemalloc.so.2
PREFERRED_PROVIDER_rpm/jemalloc = "jemalloc-src"
PREFERRED_PROVIDER_rpm/jemalloc-devel = "jemalloc-src"
# riscv64: libcgroup from our in-tree libcgroup-src (EPEL has no riscv64; the
# EPEL bridge recipes list no riscv64 packages); sm requires libcgroup-tools
PREFERRED_PROVIDER_rpm/libcgroup = "libcgroup-src"
PREFERRED_PROVIDER_rpm/libcgroup-tools = "libcgroup-src"
PREFERRED_PROVIDER_rpm/libcgroup-pam = "libcgroup-src"
PREFERRED_PROVIDER_rpm/libcgroup-devel = "libcgroup-src"
PREFERRED_PROVIDER_rpm/xen-tools = "xen-riscv64"
# riscv64 experiment: hide the stock xen recipe (x86-only spec); xen-riscv64 provides the same package names.
# Without this, runtime names like xen-tools resolve to the higher-versioned stock xen, which pulls edk2/qemu/ipxe.
BBMASK += "/recipes-xcpng/xen\.bb$"
# riscv64: hide the stock xapi recipe too; xapi-riscv64 provides the same names (xapi-idl-devel...),
# and the stock one would win them on its higher release.
BBMASK += "/recipes-xcpng/xapi\.bb$"
# xs-opam-repo links openssl, curl, libev, libffi, gmp, libpci; its recipe only declares opam and libev-devel
RDEPENDS:xs-opam-repo:append = " openssl-libs libcurl libev libffi gmp pciutils-libs"
# riscv64: busybox from our in-tree busybox-src (Kitten has no busybox)
PREFERRED_PROVIDER_rpm/busybox = "busybox-src"
# Kitten bridge cycle glibc-static <-> libxcrypt-static (hit building busybox-src)
RDEPENDS:libxcrypt-static:remove = "glibc-static"
# Kitten bridge cycle pyproject-rpm-macros <-> pyproject-srpm-macros (hit building xcp-python-libs)
RDEPENDS:pyproject-srpm-macros:remove = "pyproject-rpm-macros"
# Kitten bridge cycle rust <-> rust-std-static (hit building xentop-ng)
RDEPENDS:rust-std-static:remove = "rust"
# riscv64: hide the stock qemu recipe (x86 HVM device model); qemu-riscv64 builds the PV-backend-only
# QEMU for the xenfb console (xcpng-riscv64 #92) under the same package name.
BBMASK += "/recipes-xcpng/qemu\.bb$"
# Cycles in the runtime closure of riscv64-kitten.packages (do_layer_repo).  RPM installs a
# cycle, BitBake cannot order one, so one edge of each is dropped from the task graph; the
# packages still land in the layer repo through the other edge.
# cronie -> virtual/dailyjobs (cronie-anacron) -> cronie
RDEPENDS:cronie-anacron:remove = "cronie"
# cronie -> virtual/dailyjobs (cronie-anacron) -> crontabs -> cronie
RDEPENDS:crontabs:remove = "cronie"
RDEPENDS:python3-gobject-base:remove = "python3-gobject-base-noarch"
RDEPENDS:rpm-plugin-selinux:remove = "selinux-policy"
# selinux-policy -> virtual/selinux-policy-any_eq (selinux-policy-mls or -targeted) -> selinux-policy
RDEPENDS:selinux-policy-mls:remove = "selinux-policy"
RDEPENDS:selinux-policy-targeted:remove = "selinux-policy"
# grub2-tools -> os-prober -> systemd-udev -> grubby -> grub2-tools, and dracut -> systemd-udev ->
# grubby -> grub2-tools -> dracut.  On riscv64 the grubby of systemd-udev is the bridged
# grubby-or-sdubby rich dependency, and grubby has no virtual to break it at on riscv64.
RDEPENDS:systemd-udev:remove = "grubby"
# rsyslog is in riscv64-kitten.packages and systemd is the preferred virtual/syslog provider
RPROVIDES:rsyslog:remove = "virtual/syslog"
# riscv64: compile our userspace RPMs for rv64gc plus the bit-manipulation
# extensions Zba/Zbb/Zbs (gounthar/xcpng-riscv64-stack #336). Every machine
# we build on or run on has them (K1 build hosts, K3 dom0, V100), and the
# K1 can still run build-time tests. No V: the build hosts' vector unit is
# not the same as the targets', and Kitten's own packages stay rv64gc.
# Same flags as Kitten's %optflags on riscv64, plus -march, set through an
# rpmrc file mounted in the build container (classes/riscv64-optflags.bbclass).
# Kernels and the Xen hypervisor set their own -march and do not use %optflags.
# Set RISCV64_OPT_MARCH = "" in local.conf to build plain rv64gc.
RISCV64_OPT_MARCH ?= "rv64gc_zba_zbb_zbs"
INHERIT += "riscv64-optflags"

# kernel-xcpng-riscv64-k3 needs both: binutils comes with gcc, and only
# gcc-toolset-15-binutils knows the vector crypto extensions. Each has its own
# directory for libctf
BB_MULTI_PROVIDER_ALLOWED += "rpm/virtual/libctf.so.0___64bit_ rpm/virtual/libctf.so.0_LIBCTF_1.0__64bit_ rpm/virtual/libctf.so.0_LIBCTF_1.1__64bit_ rpm/virtual/libctf.so.0_LIBCTF_1.2__64bit_"
