/* A3: wider chain input window. Runs inside func_80078AB4, right after the window has been shrunk by
   chain length. In and out: s0 = window. s3 = current action (byte 4 = who acts, 0 = Ashley).
   a0 and every other register the function still needs are left alone; ra is saved by the function. */
#include "psx/enh/config.h"
.set noreorder
.set noat
.text
.globl enhChainWindow
enhChainWindow:
    slti  $v1, $s0, 2           /* stock minimum, moved here from the replaced instructions */
    beqz  $v1, 1f
    nop
    li    $s0, 2
1:  lbu   $v1, 4($s3)
    nop
    bnez  $v1, 2f               /* enemies acting: Ashley's defense timing stays as it was */
    slti  $v1, $s0, 11
    beqz  $v1, 2f
    lui   $v1, %hi(enhChainTable)
    addu  $v1, $v1, $s0
    lbu   $s0, %lo(enhChainTable)($v1)
2:  jr    $ra
    nop
    .align 2
enhChainTable:
    .byte ENH_CHAIN_TABLE
    .align 2
