# xentop-ng for the riscv64 dom0. XCP-ng has no package for it yet.
# Source0: git archive of tag v0.5.0 of olivierlambert/xentop-ng.
# Source1: its crates, for a build without network (make-vendor-tarball.sh).
# Patch0: olivierlambert/xentop-ng#22, still open upstream: keeps the CPU
# figure of a domain below its vCPU ceiling while VMs start and stop.
Summary: Resource monitor for the Xen hypervisor, in the style of btop
Name: xentop-ng
Version: 0.5.0
Release: 1%{?xsrel}%{?dist}
License: GPL-2.0-only
URL: https://github.com/olivierlambert/xentop-ng
Source0: xentop-ng-%{version}.tar.gz
Source1: xentop-ng-%{version}-vendor.tar.xz
Patch0: 0001-fix-cpu-stamp-the-sample-before-xenstat_get_node.patch
BuildRequires: rust >= 1.88
BuildRequires: cargo
# Defines build_rustflags: without it there is no debug information to package
BuildRequires: rust-toolset
BuildRequires: gcc
# Loaded with dlopen(), so rpm does not find it: libxenstat.so.4.x
Requires: xen-dom0-libs

%description
xentop-ng shows the CPU, memory, network and disk use of a Xen host and its
domains in a full-screen terminal interface, or as plain text in batch mode.

%prep
%autosetup -p1 -a1
# Upstream pins a toolchain for rustup; build with the distribution's
rm -f rust-toolchain.toml
mkdir -p .cargo
cat > .cargo/config.toml <<EOF
[source.crates-io]
replace-with = "vendored-sources"
[source.vendored-sources]
directory = "vendor"
EOF

%build
export RUSTFLAGS="%{build_rustflags}"
# rpm strips the binary, after taking the debug information out
export CARGO_PROFILE_RELEASE_STRIP=false
cargo build --release --frozen

%check
export RUSTFLAGS="%{build_rustflags}"
export CARGO_PROFILE_RELEASE_STRIP=false
cargo test --release --frozen

%install
install -D -m 755 target/release/xentop-ng %{buildroot}%{_bindir}/xentop-ng

%files
%license LICENSE
%doc README.md CHANGELOG.md
%{_bindir}/xentop-ng

%changelog
* Thu Dec 17 2026 Bruno Verachten <gounthar@gmail.com> - 0.5.0-1
- First package, with the fix of olivierlambert/xentop-ng#22
