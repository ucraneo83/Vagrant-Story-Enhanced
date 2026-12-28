# Entered from 0x8008187C with a0-a3 set for the stock gem step. Live there: t0 = attack,
# s3 = target limb, s5 = strike number, 24(sp) = damage type, 25(sp) = attack affinity. Passes those on as arguments 5-9.
.set noreorder
.set noat
.text
.globl enhFloorEntry
enhFloorEntry:
    lbu   $t1, 24($sp)
    lbu   $t2, 25($sp)
    addiu $sp, $sp, -48
    sw    $ra, 40($sp)
    sw    $t0, 16($sp)
    sw    $s3, 20($sp)
    sw    $s5, 32($sp)
    sw    $t1, 24($sp)
    jal   enhPhysicalFloor
    sw    $t2, 28($sp)
    lw    $ra, 40($sp)
    nop
    jr    $ra
    addiu $sp, $sp, 48

# The same from 0x800820A0 in getMagicAttackDamage; there the target limb is in s2.
.globl enhMagicEntry
enhMagicEntry:
    lbu   $t1, 24($sp)
    lbu   $t2, 25($sp)
    addiu $sp, $sp, -48
    sw    $ra, 40($sp)
    sw    $t0, 16($sp)
    sw    $s2, 20($sp)
    sw    $t1, 24($sp)
    jal   enhMagicFloor
    sw    $t2, 28($sp)
    lw    $ra, 40($sp)
    nop
    jr    $ra
    addiu $sp, $sp, 48
