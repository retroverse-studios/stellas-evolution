/* Where the ARM code goes in the 32K cartridge, and its variables in the
   ARM's RAM. The driver is the first 2K; the 6507's bank is the last 4K. */

ENTRY(Start)

MEMORY
{
    flash (rx) : ORIGIN = 0x00000800, LENGTH = 0x6800   /* $0800 to $6FFF */
    ram (rw)   : ORIGIN = 0x40001800, LENGTH = 0x0600   /* the rest is stack */
}

SECTIONS
{
    .text :
    {
        KEEP(*(.boot))
        *(.text .text.*)
        *(.rodata .rodata.*)
        . = ALIGN(4);
    } > flash

    .data :
    {
        *(.data .data.*)
    } > ram AT > flash

    .bss (NOLOAD) :
    {
        . = ALIGN(4);
        __bss_start = .;
        *(.bss .bss.* COMMON)
        . = ALIGN(4);
        __bss_end = .;
    } > ram

    /DISCARD/ : { *(.ARM.attributes) *(.comment) *(.ARM.exidx*) }
}

ASSERT(SIZEOF(.data) == 0, "no initialised variables: set them in the first call instead")
