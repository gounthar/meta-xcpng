# xcp-ng-deps from the XCP-ng RPM repository (xcp-ng-rpms/xcp-ng-deps,
# 3bbe7ce), plus a dependency list for riscv64 (gounthar/xcp-ng-deps,
# branch riscv64/kitten-deps; gounthar/xcpng-riscv64-stack#376). It holds no
# files: installing it pulls in what makes a Kitten an XCP-ng host.
inherit srpm-intree
