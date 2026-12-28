/* A7: slower Phantom Point drain. Runs inside func_80088554 where every actor with a drawn weapon is about to lose 1 PP on weapon and shield
   (once every 180 ticks, 3 s). The replaced instructions tested "weapon drawn" (word 32 of the actor, loaded into v0 in the delay slot).
   Returns in v0: 0 = no loss this time. s2 = actor number, 0 = Ashley. v1 and a0 are free here; everything else is left alone. */
#include "psx/enh/config.h"
.set noreorder
.set noat
.text
.globl enhPpDrain
enhPpDrain:
    nop
    andi  $v0, $v0, 1
    beqz  $v0, 1f
    nop
    bnez  $s2, 1f               /* enemies */
    lui   $v1, %hi(enhDrainCarry)
    lw    $a0, %lo(enhDrainCarry)($v1)
    nop
    addiu $a0, $a0, 100 - ENH_PP_DRAIN_CUT
    slti  $v0, $a0, 100
    xori  $v0, $v0, 1
    beqz  $v0, 2f
    nop
    addiu $a0, $a0, -100
2:  sw    $a0, %lo(enhDrainCarry)($v1)
1:  jr    $ra
    nop
.data
    .align 2
.globl enhDrainCarry
enhDrainCarry: .word 0          /* hundredths of a point */
