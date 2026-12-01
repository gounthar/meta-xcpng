# Keep dune build results between rounds (gounthar/xcpng-riscv64#256, #263).
#
# A patch then recompiles the modules it changes, not the whole tree. The
# build container starts empty each time, so the cache lives under TOPDIR and
# is mounted in. Copy mode: the mount and the build tree are different
# filesystems, so dune cannot hard-link between them. One cache for every
# recipe: dune keys entries by content, so sharing is safe.
#
# do_build only: rpm.bbclass passes XCPNGDEV_BUILD_OPTS to do_checkinstall_*
# as a single argument, which breaks with more than one word.

DUNE_CACHE_DIR ?= "${TOPDIR}/dune-cache"

XCPNGDEV_BUILD_OPTS:append:task-build = " -v ${DUNE_CACHE_DIR}:/home/builder/dunecache \
    -e DUNE_CACHE=enabled -e DUNE_CACHE_ROOT=/home/builder/dunecache \
    -e DUNE_CACHE_STORAGE_MODE=copy"

# podman refuses a bind mount whose source does not exist.
python build_cache_dune_setup() {
    bb.utils.mkdirhier(d.getVar("DUNE_CACHE_DIR"))
}
do_build[prefuncs] += "build_cache_dune_setup"
