# Compile the userspace RPMs with -march=${RISCV64_OPT_MARCH} on riscv64.
#
# Kitten's %optflags come from the redhat rpmrc. A macro file cannot
# override them (rpmrc values rank above macro files), so the flags used
# to be passed as `--define 'optflags ...'`. xcp-ng-dev forwards a single
# --define to rpmbuild, though, and that one replaced rpm.bbclass's
# `--define "autorev +b${PRAUTO}"`: rebuilt packages lost their +bN
# revision (gounthar/xcpng-riscv64-stack#374).
#
# This class writes the flags to an rpmrc file and mounts it as the build
# container's /etc/rpmrc, which rpm reads after the redhat one. The
# expanded %optflags and %{build_cflags} are identical to the --define
# form, and --define stays free for autorev.
#
# Set RISCV64_OPT_MARCH = "" to build plain rv64gc.

RISCV64_OPT_MARCH ??= "rv64gc_zba_zbb_zbs"
RISCV64_OPTFLAGS ??= "%{__global_compiler_flags} -fasynchronous-unwind-tables %{_frame_pointers_cflags} %{_frame_pointers_cflags_riscv64} -march=${RISCV64_OPT_MARCH}"
RISCV64_RPMRC = "${T}/riscv64-optflags.rpmrc"

riscv64_write_rpmrc() {
	printf 'optflags: riscv64 %s\n' '${RISCV64_OPTFLAGS}' > ${RISCV64_RPMRC}
	chmod 0644 ${RISCV64_RPMRC}
}

# Only recipes built in the xcp-ng-dev container (rpm.bbclass) use the
# file, and only their do_build passes XCPNGDEV_BUILD_OPTS to it.
def riscv64_optflags_on(d):
    return bool(d.getVar('RISCV64_OPT_MARCH')) and bb.data.inherits_class('rpm', d)

XCPNGDEV_BUILD_OPTS:append:task-build = "${@' -v ${RISCV64_RPMRC}:/etc/rpmrc:ro' if riscv64_optflags_on(d) else ''}"

python __anonymous () {
    if riscv64_optflags_on(d):
        d.appendVarFlag('do_build', 'prefuncs', ' riscv64_write_rpmrc')
}
