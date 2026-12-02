# Les deux écrans dans le navigateur (WebAssembly, sans ESP-IDF)
#   make                    → build/ecran_rond.wasm et build/ecran_energie.wasm
#   make SITE=<dossier>     → les copie aussi dans <dossier>/assets/instrument/ecrans/ (site KHEPRI)
# Il faut clang (≥ 15) avec la cible wasm32-wasi, wasm-ld et la bibliothèque C wasi-libc :
#   Ubuntu / WSL : sudo apt install clang lld wasi-libc libclang-rt-dev-wasm32
#   Windows, macOS : wasi-sdk (github.com/WebAssembly/wasi-sdk), puis make CC=<wasi-sdk>/bin/clang
ROOT := ../..
LV := $(ROOT)/components/lvgl
P := $(ROOT)/components/khepri_proto
CC ?= clang
ifeq ($(origin CC),default)
CC := clang
endif
VER = $(shell sed -n 's/^set(PROJECT_VER "\(.*\)")/\1/p' $(ROOT)/$(1)/CMakeLists.txt)
FONTS := $(wildcard $(ROOT)/components/kh_fonts/fonts/*.c)
COMMON := $(FONTS) $(P)/src/kh_model.c $(P)/src/khepri_espnow.c web_lv.c
# LVGL comme dans sdkconfig.defaults des deux écrans
DEFS := -DLV_CONF_SKIP -DLV_LVGL_H_INCLUDE_SIMPLE -DLV_MEM_CUSTOM=1 -DLV_COLOR_DEPTH=16 -DLV_COLOR_16_SWAP=0 \
        -DLV_DISP_DEF_REFR_PERIOD=16 -DLV_INDEV_DEF_READ_PERIOD=20 -DLV_CIRCLE_CACHE_SIZE=16 \
        -DLV_USE_THEME_DEFAULT=1 -DLV_THEME_DEFAULT_DARK=1 -DLV_USE_PERF_MONITOR=0 -DLV_USE_LOG=0 \
        -DLV_FONT_MONTSERRAT_14=1 -DLV_USE_KEYBOARD=1 -DLV_USE_TEXTAREA=1 -DLV_USE_LIST=1 -DLV_USE_TILEVIEW=1
INC := -I. -I$(LV) -I$(LV)/src -I$(P)/include -I$(ROOT)/components/kh_common/include -I$(ROOT)/components/kh_fonts/include
CFLAGS := --target=wasm32-wasi -O2 -w $(DEFS) $(INC)
LDFLAGS := --target=wasm32-wasi -mexec-model=reactor -Wl,--strip-all -Wl,-z,stack-size=524288 -Wl,--initial-memory=8388608
LV_SRC := $(shell find $(LV)/src -name '*.c')
LV_OBJ := $(patsubst $(LV)/src/%.c,build/obj/lv/%.o,$(LV_SRC))

all: build/ecran_rond.wasm build/ecran_energie.wasm
ifdef SITE
	mkdir -p "$(SITE)/assets/instrument/ecrans"
	cp build/ecran_rond.wasm build/ecran_energie.wasm "$(SITE)/assets/instrument/ecrans/"
	python3 version.py "$(SITE)/assets/instrument/ecrans/ecrans.json" "$(call VER,ecran_rond_1.75)" "$(call VER,ecran_energie_1.64)"
endif

build/obj/lv/%.o: $(LV)/src/%.c
	@mkdir -p $(dir $@)
	@$(CC) $(CFLAGS) -c $< -o $@
build/liblv.a: $(LV_OBJ)
	@llvm-ar rcs $@ $^ 2>/dev/null || ar rcs $@ $^

build/ecran_rond.wasm: web_rond.c $(ROOT)/ecran_rond_1.75/main/khepri_screen.c $(COMMON) build/liblv.a web_lv.h
	$(CC) $(CFLAGS) -DKH_FW='"$(call VER,ecran_rond_1.75)"' -I$(ROOT)/ecran_rond_1.75/main $(LDFLAGS) -o $@ $(filter %.c,$^) build/liblv.a -lm
build/ecran_energie.wasm: web_energie.c $(ROOT)/ecran_energie_1.64/main/energie_screen.c $(COMMON) build/liblv.a web_lv.h
	$(CC) $(CFLAGS) -DKH_FW='"$(call VER,ecran_energie_1.64)"' -I$(ROOT)/ecran_energie_1.64/main $(LDFLAGS) -o $@ $(filter %.c,$^) build/liblv.a -lm

clean:
	rm -rf build
.PHONY: all clean
