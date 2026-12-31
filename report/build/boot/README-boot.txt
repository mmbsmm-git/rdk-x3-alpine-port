Boot facts come from the official hobot-boot/boot.cmd:
  imagefile="Image"; ext4load ... ${prefix}hobot/${fdtfile}
  setenv bootargs "console=tty1 console=ttyS0,921600 video=hobot:x3sdb-hdmi rootfstype=ext4 rw rootwait root=/dev/mmcblk${devnum}p${devplist} ..."
config.txt is an EMPTY template for the official dtoverlay command; the board's
U-Boot environment supplies prefix/fdtfile/devnum/devplist. Nothing here writes
to eMMC or U-Boot.
