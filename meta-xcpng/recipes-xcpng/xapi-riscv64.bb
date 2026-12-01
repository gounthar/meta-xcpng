# xapi for riscv64, from the RISC-V xen-api fork (see the spec).
inherit srpm-intree
SRPM_NAME = "xapi"
SPECFILE = "SPECS/xapi-riscv64.spec"
PACKAGES = ""
# Runtime requirements BitBake cannot derive (srpm-intree): the OCaml module
# provides (ocaml(Stdlib__*) = hash) come from ocaml-runtime.
RDEPENDS:xapi-idl-devel = "ocaml-runtime xs-opam-repo glibc"
RDEPENDS:xapi-client-devel = "xapi-idl-devel xs-opam-repo ocaml-runtime"

# Keep dune build results between rounds (gounthar/xcpng-riscv64#256): a xenopsd
# patch then recompiles the modules it changes, not all of xen-api. The build
# container starts empty each time, so the cache lives under TOPDIR and is
# mounted in. Copy mode: the mount and the build tree are different
# filesystems, so dune cannot hard-link between them.
# rpm.bbclass passes XCPNGDEV_BUILD_OPTS as one argument in do_checkinstall_*;
# PACKAGES is empty here, so that task does not exist for this recipe.
DUNE_CACHE_DIR ?= "${TOPDIR}/dune-cache"
XCPNGDEV_BUILD_OPTS:append = " -v ${DUNE_CACHE_DIR}:/home/builder/dunecache \
    -e DUNE_CACHE=enabled -e DUNE_CACHE_ROOT=/home/builder/dunecache \
    -e DUNE_CACHE_STORAGE_MODE=copy"

# podman refuses a bind mount whose source does not exist.
python dune_cache_mkdir() {
    bb.utils.mkdirhier(d.getVar("DUNE_CACHE_DIR"))
}
do_build[prefuncs] += "dune_cache_mkdir"
