# nbd built from XCP-ng's own packaging (xcp-ng-rpms/nbd, branch 8.3, the
# 3.25-2.1 spec the x86 XCP-ng 8.3 dom0 runs). xapi attaches VDIs to dom0
# through nbd_client_manager.py, which runs nbd-client; EPEL's nbd (the
# dnf-bridge proxy in meta-almalinux) has no riscv64 build.
inherit srpm-intree
SRPM_NAME = "nbd"
PACKAGES = "${SRPM_NAME}"
