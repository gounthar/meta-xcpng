# guest-templates-json from the XCP-ng RPM repository (xcp-ng-rpms/guest-templates-json
# 2.1.1-1.2), plus riscv64 templates and a loader that inserts only the
# templates the host's architecture runs (gounthar/guest-templates-json,
# branch feat/riscv64-templates; gounthar/xcpng-riscv64-stack#376, D168).
# noarch Python and JSON. Its BuildRequires (python3-devel, python-setuptools,
# python-jsonschema >= 4.0, systemd-devel) are in Kitten riscv64; data-pv
# requires linux-guest-loader, which riscv64 does not have, so that
# subpackage is built but not installable there.
inherit srpm-intree
