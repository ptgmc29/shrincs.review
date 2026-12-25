/* MSP430F2618 memory map (datasheet SLAS541): RAM 0x1100-0x30FF (8 KB), flash 0x3100-0xFFBF and 0x10000-0x1FFFF (116 KB), vectors 0xFFC0-0xFFFF */
MEMORY {
  RAM   (rwx) : ORIGIN = 0x1100,  LENGTH = 0x2000
  ROM   (rx)  : ORIGIN = 0x3100,  LENGTH = 0xCEC0
  VECT  (rx)  : ORIGIN = 0xFFC0,  LENGTH = 0x40
  HIROM (rx)  : ORIGIN = 0x10000, LENGTH = 0x10000
}
ENTRY(_start)
SECTIONS {
  .vectors : { KEEP(*(.resetvec)) } > VECT
  .rodata  : { *(.rodata.p521_ecmult_gen_prec_table) } > ROM
  .text    : { *(.text .text.*) } > HIROM
  .rodata2 : { *(.rodata .rodata.* .lower.rodata* .upper.rodata* .either.rodata*) } > HIROM
  .data    : { *(.data .data.* .lower.data* .either.data*) } > RAM AT > HIROM
  .bss     : { *(.bss .bss.* .lower.bss* .either.bss* COMMON) } > RAM
  /DISCARD/ : { *(.comment) *(.MSP430.attributes) }
}
