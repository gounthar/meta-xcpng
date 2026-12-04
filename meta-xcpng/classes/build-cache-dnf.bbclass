# Keep the dnf package cache between RPM builds (gounthar/xcpng-riscv64#261).
#
# Each build starts a fresh build-env container that runs "dnf update" and
# "dnf builddep" from an empty cache. Mount a host directory as /var/cache/dnf
# and a dnf.conf that keeps downloaded packages. metadata_expire=0 makes dnf
# check every repo's repomd.xml on each run, so a rebuilt local build
# dependency (the bdeps repo) is never served from stale metadata; unchanged
# metadata and package files are reused.
#
# do_build only: rpm.bbclass passes XCPNGDEV_BUILD_OPTS to do_checkinstall_*
# as a single argument, which breaks with more than one word.

BUILD_CACHES_DIR ?= "${TOPDIR}/build-caches"
DNF_CACHE_DIR ?= "${BUILD_CACHES_DIR}/dnf"
DNF_CACHE_CONF ?= "${BUILD_CACHES_DIR}/dnf.conf"

XCPNGDEV_BUILD_OPTS:append:task-build = " -v ${DNF_CACHE_DIR}:/var/cache/dnf \
    -v ${DNF_CACHE_CONF}:/etc/dnf/dnf.conf:ro"

# Same [main] as the build-env image, plus the two cache settings.
python build_cache_dnf_setup() {
    bb.utils.mkdirhier(d.getVar("DNF_CACHE_DIR"))
    conf = d.getVar("DNF_CACHE_CONF")
    content = ("[main]\ngpgcheck=1\ninstallonly_limit=3\n"
               "clean_requirements_on_remove=True\nbest=True\n"
               "skip_if_unavailable=False\nkeepcache=1\nmetadata_expire=0\n")
    try:
        with open(conf) as f:
            if f.read() == content:
                return
    except FileNotFoundError:
        pass
    with open(conf + ".tmp", "w") as f:
        f.write(content)
    os.replace(conf + ".tmp", conf)
}
do_build[prefuncs] += "build_cache_dnf_setup"
