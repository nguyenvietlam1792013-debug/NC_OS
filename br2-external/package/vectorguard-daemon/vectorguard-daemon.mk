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

$(eval $(cmake-package))
