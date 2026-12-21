################################################################################
#
# nc-phone-ui
#
################################################################################

NC_PHONE_UI_VERSION = 1.0.0
NC_PHONE_UI_SITE = $(BR2_EXTERNAL_NCOS_PATH)/../nc-phone-ui
NC_PHONE_UI_SITE_METHOD = local
NC_PHONE_UI_INSTALL_TARGET = YES
NC_PHONE_UI_DEPENDENCIES = python3 python3-tk

define NC_PHONE_UI_INSTALL_TARGET_CMDS
	rm -rf $(TARGET_DIR)/usr/share/nc-phone-ui
	mkdir -p $(TARGET_DIR)/usr/share/nc-phone-ui $(TARGET_DIR)/usr/bin
	cp -a $(@D)/. $(TARGET_DIR)/usr/share/nc-phone-ui/
	find $(TARGET_DIR)/usr/share/nc-phone-ui -type d -name '__pycache__' -exec rm -rf {} +
	chmod 0755 $(TARGET_DIR)/usr/share/nc-phone-ui/main.py
	ln -sf /usr/share/nc-phone-ui/main.py $(TARGET_DIR)/usr/bin/nc-phone-ui
endef

$(eval $(generic-package))
