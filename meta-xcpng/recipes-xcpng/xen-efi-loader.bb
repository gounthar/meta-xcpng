# Starts Xen from UEFI firmware on riscv64, where neither GRUB nor Xen
# itself can. Source: xen-efi-loader/ in gounthar/xcpng-riscv64-stack at
# beb96cc39c, archived with
#   git archive --prefix=xen-efi-loader-1.0.0/ beb96cc39c:xen-efi-loader | gzip -9n
# dtc-1.7.2.tar.gz is kernel.org's, for its libfdt.
inherit srpm-intree
