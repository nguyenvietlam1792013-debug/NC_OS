################################################################################
#
# python3-tk
#
################################################################################

PYTHON3_TK_VERSION = 1.0.0
PYTHON3_TK_SOURCE =
PYTHON3_TK_INSTALL_TARGET = YES
PYTHON3_TK_DEPENDENCIES = python3 tk xlib_libX11

define PYTHON3_TK_BUILD_CMDS
	mkdir -p $(@D)
	$(TARGET_CC) $(TARGET_CFLAGS) -fPIC -shared \
		-DPy_BUILD_CORE_MODULE=1 -DWITH_APPINIT=1 \
		-I$(PYTHON3_DIR)/Modules \
		-I$(PYTHON3_DIR)/Include \
		-I$(PYTHON3_DIR)/Include/internal \
		-I$(STAGING_DIR)/usr/include/python$(PYTHON3_VERSION_MAJOR) \
		-I$(STAGING_DIR)/usr/include \
		$(PYTHON3_DIR)/Modules/_tkinter.c \
		$(PYTHON3_DIR)/Modules/tkappinit.c \
		-L$(STAGING_DIR)/usr/lib \
		-ltk8.6 -ltcl8.6 -lX11 -lpython$(PYTHON3_VERSION_MAJOR) \
		$(TARGET_LDFLAGS) \
		-o $(@D)/_tkinter.so
endef

define PYTHON3_TK_INSTALL_TARGET_CMDS
	$(INSTALL) -D -m 0755 $(@D)/_tkinter.so \
		$(TARGET_DIR)/usr/lib/python$(PYTHON3_VERSION_MAJOR)/lib-dynload/_tkinter.so
	rm -rf $(TARGET_DIR)/usr/lib/python$(PYTHON3_VERSION_MAJOR)/tkinter
	mkdir -p $(TARGET_DIR)/usr/lib/python$(PYTHON3_VERSION_MAJOR)/tkinter
	cp -a $(PYTHON3_DIR)/Lib/tkinter/. \
		$(TARGET_DIR)/usr/lib/python$(PYTHON3_VERSION_MAJOR)/tkinter/
	rm -rf $(TARGET_DIR)/usr/lib/python$(PYTHON3_VERSION_MAJOR)/tkinter/test
	find $(TARGET_DIR)/usr/lib/python$(PYTHON3_VERSION_MAJOR)/tkinter \
		-type d -name '__pycache__' -exec rm -rf {} +
endef

$(eval $(generic-package))
