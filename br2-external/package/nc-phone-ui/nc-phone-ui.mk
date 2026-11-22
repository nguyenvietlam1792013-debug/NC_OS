################################################################################
#
# nc-phone-ui
#
################################################################################

NC_PHONE_UI_VERSION = 1.0.0
NC_PHONE_UI_SITE = $(BR2_EXTERNAL_NCOS_PATH)/../nc-phone-ui
NC_PHONE_UI_SITE_METHOD = local
NC_PHONE_UI_INSTALL_TARGET = YES
NC_PHONE_UI_DEPENDENCIES = python3

define NC_PHONE_UI_INSTALL_TARGET_CMDS
	mkdir -p $(TARGET_DIR)/usr/share/nc-phone-ui
	cp -r $(@D)/* $(TARGET_DIR)/usr/share/nc-phone-ui/
	ln -sf /usr/share/nc-phone-ui/main.py $(TARGET_DIR)/usr/bin/nc-phone-ui
	chmod +x $(TARGET_DIR)/usr/share/nc-phone-ui/main.py
	chmod +x $(TARGET_DIR)/usr/bin/nc-phone-ui
endef

$(eval $(generic-package))
