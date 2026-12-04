# ccache for C/C++ RPM builds (gounthar/xcpng-riscv64#262).
#
# xcp-ng-dev --ccache=DIR mounts DIR as CCACHE_DIR and puts /usr/lib64/ccache
# first in PATH, but the build-env image has no ccache and AlmaLinux Kitten
# does not package it (EPEL does, with no riscv64). Use upstream's static
# riscv64 build instead: fetched once, checked against a pinned sha256 (its
# minisign signature was checked by hand against the key on ccache.dev when
# the pin was set), and mounted read-only at /usr/lib64/ccache together with
# compiler-named symlinks, which is how ccache masquerades as the compiler.
#
# The source directory name carries the git revision (xen-riscv64-<rev>), so
# BASEDIR + NOHASHDIR let a new pin hit the entries of the previous one. Cost:
# debug info of a cached object can name the previous build directory.
#
# do_build only: rpm.bbclass passes XCPNGDEV_BUILD_OPTS to do_checkinstall_*
# as a single argument, which breaks with more than one word.

BUILD_CACHES_DIR ?= "${TOPDIR}/build-caches"
CCACHE_VERSION ?= "4.14.4"
CCACHE_SHA256 ?= "ec96350ce9f17ddab6092a91d80e4044eb5505a43b7d36b62c0827456769a504"
CCACHE_URL ?= "https://github.com/ccache/ccache/releases/download/v${CCACHE_VERSION}/ccache-${CCACHE_VERSION}-linux-riscv64-musl-static.tar.xz"
CCACHE_BIN_DIR ?= "${BUILD_CACHES_DIR}/ccache-bin-${CCACHE_VERSION}"
CCACHE_STORE ?= "${BUILD_CACHES_DIR}/ccache"
CCACHE_MAXSIZE ?= "10G"

XCPNGDEV_BUILD_OPTS:append:task-build = " --ccache=${CCACHE_STORE} \
    -v ${CCACHE_BIN_DIR}:/usr/lib64/ccache:ro \
    -e CCACHE_BASEDIR=/home/builder -e CCACHE_NOHASHDIR=1 \
    -e CCACHE_MAXSIZE=${CCACHE_MAXSIZE}"

python build_cache_ccache_setup() {
    import hashlib, tarfile, urllib.request
    bindir = d.getVar("CCACHE_BIN_DIR")
    binary = os.path.join(bindir, "ccache")
    if not os.path.exists(binary):
        tmp = bindir + ".tmp"
        bb.utils.remove(tmp, recurse=True)
        bb.utils.mkdirhier(tmp)
        tarball = os.path.join(tmp, "ccache.tar.xz")
        urllib.request.urlretrieve(d.getVar("CCACHE_URL"), tarball)
        with open(tarball, "rb") as f:
            got = hashlib.sha256(f.read()).hexdigest()
        if got != d.getVar("CCACHE_SHA256"):
            bb.fatal("ccache tarball sha256 %s, expected %s" % (got, d.getVar("CCACHE_SHA256")))
        with tarfile.open(tarball) as t:
            member = next(m for m in t.getmembers() if m.name.endswith("/ccache") and m.isfile())
            with t.extractfile(member) as src, open(os.path.join(tmp, "ccache"), "wb") as dst:
                dst.write(src.read())
        os.chmod(os.path.join(tmp, "ccache"), 0o755)
        os.remove(tarball)
        for cc in ("gcc", "cc", "g++", "c++"):
            os.symlink("ccache", os.path.join(tmp, cc))
        os.rename(tmp, bindir)
    bb.utils.mkdirhier(d.getVar("CCACHE_STORE"))
}
do_build[prefuncs] += "build_cache_ccache_setup"
