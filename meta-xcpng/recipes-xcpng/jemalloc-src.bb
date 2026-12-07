# jemalloc built from EPEL 10's source RPM (jemalloc-5.3.0-10.el10_1.src.rpm,
# unchanged): EPEL has no riscv64 tree, and xapi.service starts xapi with
# LD_PRELOAD=/usr/lib64/libjemalloc.so.2 (gounthar/xcpng-riscv64-stack#346).
inherit srpm-intree
SRPM_NAME = "jemalloc"
PACKAGES = "${SRPM_NAME}"

# srpm-intree turns "BuildRequires: /usr/bin/xsltproc" into
# rpm//usr/bin/xsltproc, which no recipe provides: the bridge names a file
# provide only when several packages share it. libxslt ships xsltproc; in
# the build container dnf still resolves the file path from the repo.
DEPENDS:remove = "rpm//usr/bin/xsltproc"
DEPENDS:append = " rpm/libxslt"

# The spec wants valgrind-devel on %{valgrind_arches}. That %ifarch is
# evaluated twice: by the parsing host's rpmspec (DEPENDS) and by Kitten's
# rpmbuild in the container. Put valgrind-devel in the build-deps repo
# either way, so the two macro sets cannot disagree; unused if not wanted.
DEPENDS:append = " rpm/valgrind-devel"

# Runtime deps of the main package, as in the bridged aarch64 RPM
# (srpm-intree cannot read them from the spec).
RDEPENDS:jemalloc = "bash glibc"
