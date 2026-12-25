ENTRY(_start)
SECTIONS { . = 0; .vectors : { KEEP(*(.vectors)) } . = 0x400; .text : { *(.text*) } .rodata : { *(.rodata*) } .data : { *(.data*) } .bss : { *(.bss*) *(COMMON) } }
