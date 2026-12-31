# RDK X3 official BSP inventory (analysis stage)

- unpacked files: 14749, total 229.53 MiB
- ELF files: 1123
- ELF requiring glibc symbol versions / ld-linux interpreter: 78
- kernel images: 4, dtb: 12, .ko: 1042, firmware: 43
- udev/rules files: 7

## ELF with glibc requirements (top 80)

- `bin/brcm_patchram_plus` interp=/lib/ld-linux-aarch64.so.1 ver=GLIBC_2.17
- `bin/rtk_hciattach` interp=/lib/ld-linux-aarch64.so.1 ver=GLIBC_2.17
- `lib/libical.so.3.0.6` interp=None ver=GLIBC_2.17
- `lib/libicalss.so.3.0.6` interp=None ver=GLIBC_2.17
- `lib/libicalvcal.so.3.0.6` interp=None ver=GLIBC_2.17
- `lib/libtermcap.so` interp=None ver=GLIBC_2.17
- `sbin/rtlbtmp` interp=/lib/ld-linux-aarch64.so.1 ver=GLIBC_2.17
- `usr/bin/adbd` interp=/lib/ld-linux-aarch64.so.1 ver=GLIBC_2.17
- `usr/bin/devmem` interp=/lib/ld-linux-aarch64.so.1 ver=GLIBC_2.17
- `usr/bin/edid-decode-linux-tv` interp=/lib/ld-linux-aarch64.so.1 ver=GCC_3.0,GLIBCXX_3.4,GLIBCXX_3.4.21,GLIBC_2.17,GLIBC_2.29
- `usr/bin/get_edid_raw_data` interp=/lib/ld-linux-aarch64.so.1 ver=GLIBC_2.17,GLIBC_2.34
- `usr/bin/get_hdmi_res` interp=/lib/ld-linux-aarch64.so.1 ver=GLIBC_2.17,GLIBC_2.34
- `usr/bin/hobot_display_service` interp=/lib/ld-linux-aarch64.so.1 ver=GLIBC_2.17,GLIBC_2.34
- `usr/bin/hobot_parse_std_timing` interp=/lib/ld-linux-aarch64.so.1 ver=GLIBC_2.17,GLIBC_2.34
- `usr/bin/hrut_390camtype` interp=/lib/ld-linux-aarch64.so.1 ver=GLIBC_2.17,GLIBC_2.34
- `usr/bin/hrut_boardid` interp=/lib/ld-linux-aarch64.so.1 ver=GLIBC_2.17,GLIBC_2.34
- `usr/bin/hrut_bpu` interp=None ver=GLIBC_2.17,GLIBC_2.34
- `usr/bin/hrut_bpuprofile` interp=/lib/ld-linux-aarch64.so.1 ver=GLIBC_2.17,GLIBC_2.33,GLIBC_2.34
- `usr/bin/hrut_cleanuserdata` interp=/lib/ld-linux-aarch64.so.1 ver=GLIBC_2.17,GLIBC_2.33,GLIBC_2.34
- `usr/bin/hrut_count` interp=/lib/ld-linux-aarch64.so.1 ver=GLIBC_2.17,GLIBC_2.34
- `usr/bin/hrut_ddr` interp=/lib/ld-linux-aarch64.so.1 ver=GLIBC_2.17,GLIBC_2.33,GLIBC_2.34
- `usr/bin/hrut_ddr_alterpara` interp=/lib/ld-linux-aarch64.so.1 ver=GLIBC_2.17,GLIBC_2.34
- `usr/bin/hrut_ddr_ecc` interp=/lib/ld-linux-aarch64.so.1 ver=GLIBC_2.17,GLIBC_2.34
- `usr/bin/hrut_ddr_freq` interp=/lib/ld-linux-aarch64.so.1 ver=GLIBC_2.17,GLIBC_2.34
- `usr/bin/hrut_duid` interp=/lib/ld-linux-aarch64.so.1 ver=GLIBC_2.17,GLIBC_2.34
- `usr/bin/hrut_eeprom` interp=/lib/ld-linux-aarch64.so.1 ver=GLIBC_2.17,GLIBC_2.34
- `usr/bin/hrut_hbm` interp=/lib/ld-linux-aarch64.so.1 ver=GLIBC_2.17,GLIBC_2.33,GLIBC_2.34
- `usr/bin/hrut_ina226` interp=/lib/ld-linux-aarch64.so.1 ver=GLIBC_2.17,GLIBC_2.34
- `usr/bin/hrut_ip` interp=/lib/ld-linux-aarch64.so.1 ver=GLIBC_2.17,GLIBC_2.34
- `usr/bin/hrut_ipfull` interp=/lib/ld-linux-aarch64.so.1 ver=GLIBC_2.17,GLIBC_2.34
- `usr/bin/hrut_logmask` interp=/lib/ld-linux-aarch64.so.1 ver=GLIBC_2.17,GLIBC_2.34
- `usr/bin/hrut_mac` interp=/lib/ld-linux-aarch64.so.1 ver=GLIBC_2.17,GLIBC_2.34
- `usr/bin/hrut_otaserver` interp=/lib/ld-linux-aarch64.so.1 ver=GLIBC_2.17,GLIBC_2.34
- `usr/bin/hrut_otastatus` interp=/lib/ld-linux-aarch64.so.1 ver=GLIBC_2.17,GLIBC_2.34
- `usr/bin/hrut_resetreason` interp=/lib/ld-linux-aarch64.so.1 ver=GLIBC_2.17,GLIBC_2.34
- `usr/bin/hrut_socuid` interp=/lib/ld-linux-aarch64.so.1 ver=GLIBC_2.17,GLIBC_2.34
- `usr/bin/hrut_somid` interp=/lib/ld-linux-aarch64.so.1 ver=GLIBC_2.17,GLIBC_2.34
- `usr/bin/hrut_updateflag` interp=/lib/ld-linux-aarch64.so.1 ver=GLIBC_2.17,GLIBC_2.34
- `usr/bin/perf` interp=/lib/ld-linux-aarch64.so.1 ver=GLIBC_2.17,GLIBC_2.28
- `usr/bin/procrank` interp=/lib/ld-linux-aarch64.so.1 ver=GLIBC_2.17
- `usr/bin/resize_tty` interp=/lib/ld-linux-aarch64.so.1 ver=GLIBC_2.17
- `usr/bin/sign-file` interp=/lib/ld-linux-aarch64.so.1 ver=GLIBC_2.17,GLIBC_2.34
- `usr/bin/tinycap` interp=/lib/ld-linux-aarch64.so.1 ver=GLIBC_2.17,GLIBC_2.34
- `usr/bin/tinymix` interp=/lib/ld-linux-aarch64.so.1 ver=GLIBC_2.17,GLIBC_2.34
- `usr/bin/tinypcminfo` interp=/lib/ld-linux-aarch64.so.1 ver=GLIBC_2.17,GLIBC_2.34
- `usr/bin/tinyplay` interp=/lib/ld-linux-aarch64.so.1 ver=GLIBC_2.17,GLIBC_2.34
- `usr/bin/x3dispinit` interp=/lib/ld-linux-aarch64.so.1 ver=GLIBC_2.17
- `usr/lib/aarch64-linux-gnu/libbfd-2.31.1.20180818.so` interp=None ver=GLIBC_2.17
- `usr/lib/aarch64-linux-gnu/libtinyalsa.so.2.0.0` interp=None ver=GLIBC_2.17,GLIBC_2.34
- `usr/lib/hbmedia/libhbmedia.so` interp=None ver=GLIBC_2.17,GLIBC_2.34
- `usr/lib/hbmedia/libhbplayer.so` interp=None ver=GLIBC_2.17,GLIBC_2.34
- `usr/lib/hbmedia/libiar.so` interp=None ver=GLIBC_2.17,GLIBC_2.33,GLIBC_2.34
- `usr/lib/hbmedia/libisp.so.1.0.1` interp=None ver=GLIBC_2.17,GLIBC_2.33,GLIBC_2.34
- `usr/lib/hbmedia/libisp_algo.so` interp=None ver=GLIBC_2.17
- `usr/lib/hbmedia/libmultimedia.so.1.2.2` interp=None ver=GLIBC_2.17,GLIBC_2.32,GLIBC_2.33,GLIBC_2.34
- `usr/lib/hbmedia/libvio.so.2` interp=None ver=GLIBC_2.17,GLIBC_2.32,GLIBC_2.33,GLIBC_2.34
- `usr/lib/libalog.so` interp=None ver=GLIBC_2.17
- `usr/lib/libcam.so` interp=None ver=GLIBC_2.17,GLIBC_2.33,GLIBC_2.34
- `usr/lib/libdiag.so` interp=None ver=GLIBCXX_3.4,GLIBC_2.17,GLIBC_2.34
- `usr/lib/libdiaglib.so` interp=None ver=GLIBC_2.17,GLIBC_2.34
- `usr/lib/libdiagshm.so` interp=None ver=GLIBC_2.17,GLIBC_2.33,GLIBC_2.34
- `usr/lib/libefuse.so` interp=None ver=GLIBC_2.17
- `usr/lib/libffmedia.so.1.1.2` interp=None ver=GLIBC_2.17
- `usr/lib/libgdcbin.so` interp=None ver=GLIBC_2.17
- `usr/lib/libhbaudio.so` interp=None ver=GLIBC_2.17,GLIBC_2.33
- `usr/lib/libhbmem.so.0.2.0` interp=None ver=GLIBC_2.17,GLIBC_2.34
- `usr/lib/libhbpkg.so` interp=None ver=GLIBC_2.17,GLIBC_2.33,GLIBC_2.34
- `usr/lib/libhbusb_gadget.so` interp=None ver=GLIBC_2.17
- `usr/lib/libi2c4_keros.so` interp=None ver=GLIBC_2.17
- `usr/lib/libion.so` interp=None ver=GLIBC_2.17
- `usr/lib/libkeros.so` interp=None ver=GLIBC_2.17
- `usr/lib/liblt8618.so` interp=None ver=GLIBC_2.17
- `usr/lib/libplatform_hbm.so` interp=None ver=GLIBC_2.17
- `usr/lib/librpmsg.so` interp=None ver=GLIBC_2.17
- `usr/lib/libsfmu.so` interp=None ver=GLIBC_2.17,GLIBC_2.33,GLIBC_2.34
- `usr/lib/libsys_notify.so` interp=None ver=GLIBC_2.17,GLIBC_2.34
- `usr/lib/libsyslib.so` interp=None ver=GLIBC_2.17
- `usr/lib/libtestlib.so` interp=None ver=GLIBC_2.17,GLIBC_2.33,GLIBC_2.34

## Kernel images

- `boot/Image` 18.67 MiB
- `usr/src/linux-headers-4.14.87/arch/arm64/kernel/vmlinux.lds` 10.5 KiB
- `usr/src/linux-headers-4.14.87/include/asm-generic/vmlinux.lds.h` 28.0 KiB
- `usr/src/linux-headers-4.14.87/scripts/gdb/vmlinux-gdb.py` 721 B

## DTBs

- `boot/hobot/hobot-dtb.img` 752.0 KiB
- `boot/hobot/hobot-j3-dvb.dtb` 94.1 KiB
- `boot/hobot/hobot-x3-cm.dtb` 91.4 KiB
- `boot/hobot/hobot-x3-dvb.dtb` 97.6 KiB
- `boot/hobot/hobot-x3-pi.dtb` 90.3 KiB
- `boot/hobot/hobot-x3-pi_v2_1.dtb` 90.7 KiB
- `boot/hobot/hobot-x3-sdb.dtb` 90.8 KiB
- `boot/hobot/hobot-x3-sdb_v4.dtb` 90.6 KiB
- `boot/hobot/hobot-xj3-cvb.dtb` 93.2 KiB
- `boot/hobot/hobot-xj3-dtb.img` 753.0 KiB
- `boot/overlays/dtoverlay_test.dtbo` 199 B
- `boot/overlays/ion_resize.dtbo` 491 B
