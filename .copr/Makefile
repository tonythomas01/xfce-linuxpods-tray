# SRPM recipe for Copr's "make_srpm" SCM method.
# Runs inside Copr's mock chroot on a checkout of this repo:
#   make -f .copr/Makefile srpm outdir=<dir> spec=<spec>
#
# It builds the source tarball from the checkout, then an SRPM from the spec.

.PHONY: srpm

srpm:
	@command -v rpmbuild >/dev/null 2>&1 || dnf -y install rpm-build
	@set -e; \
	VERSION=$$(awk '/^Version:/{print $$2}' xfce-linuxpods-tray.spec); \
	PKG=xfce-linuxpods-tray-$$VERSION; \
	rm -rf /tmp/srpm-build && mkdir -p /tmp/srpm-build/$$PKG; \
	tar --exclude=.git --exclude=.copr --exclude='*.tar.gz' -cf - . | tar -xf - -C /tmp/srpm-build/$$PKG; \
	tar -C /tmp/srpm-build -czf $(PWD)/$$PKG.tar.gz $$PKG; \
	rpmbuild -bs --define "_sourcedir $(PWD)" --define "_srcrpmdir $(outdir)" xfce-linuxpods-tray.spec
