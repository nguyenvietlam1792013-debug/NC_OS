################################################################################
#
# vectorguard-daemon
#
################################################################################

VECTORGUARD_DAEMON_VERSION = 1.0.0
VECTORGUARD_DAEMON_SITE = $(BR2_EXTERNAL_NCOS_PATH)/../vectorguard-daemon
VECTORGUARD_DAEMON_SITE_METHOD = local
VECTORGUARD_DAEMON_INSTALL_TARGET = YES
VECTORGUARD_DAEMON_DEPENDENCIES = openssl

define VECTORGUARD_DAEMON_BUILD_CMDS
	$(MAKE) $(TARGET_CONFIGURE_OPTS) -C $(@D)
endef

define VECTORGUARD_DAEMON_INSTALL_TARGET_CMDS
	$(INSTALL) -D -m 0755 $(@D)/build/nc-vectorguard $(TARGET_DIR)/usr/bin/nc-vectorguard
endef

$(eval $(cmake-package))
