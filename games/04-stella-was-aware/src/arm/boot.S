/* The ARM code's entry. The cartridge's driver calls $0800 in ARM mode
   when the 6507 writes CALLFN; this switches to Thumb, runs main(), and
   returns to the driver. Stella and the browser player start at $0808,
   already in Thumb. Nothing else is set up here: main() clears its own
   variables on the first call, and the build refuses initialised data
   (arm.ld). */

        .syntax unified
        .section .boot, "ax", %progbits
        .global Start

        .arm
Start:
        add     r0, pc, #1      @ pc reads as Start+8: the Thumb code below
        bx      r0

        .thumb
        push    {lr}            @ the driver's return, in ARM mode
        bl      main
        pop     {r0}
        bx      r0
