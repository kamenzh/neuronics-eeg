/*
 * Level 5 interrupt. See fast_off.h. ESP-IDF v5.5.7 leaves levels 5 to the user: components/
 * xtensa/xtensa_vectors.S saves a0 in EXCSAVE_5 and jumps to the weak symbol xt_highint5.
 * Only a0, a2 and a3 are used, nothing is written to the stack, and no other function is called.
 */
#include <xtensa/coreasm.h>
#include <xtensa/corebits.h>
#include <xtensa/config/system.h>

    .section .iram1, "ax"
    .align      4
    .literal_position
    .align      4
    .global     xt_highint5
    .type       xt_highint5, @function
xt_highint5:
    movi    a0, neu_fast_off
    s32i    a2, a0, 0
    s32i    a3, a0, 4
    l32i    a2, a0, 16              /* START low */
    l32i    a3, a0, 20
    s32i    a3, a2, 0
    l32i    a2, a0, 24              /* IF_EN low */
    l32i    a3, a0, 28
    s32i    a3, a2, 0
    memw                            /* both writes have left the CPU */
    rsr     a3, CCOUNT
    s32i    a3, a0, 8
    l32i    a2, a0, 32              /* acknowledge */
    l32i    a3, a0, 36
    s32i    a3, a2, 0
    l32i    a3, a0, 12
    addi    a3, a3, 1
    s32i    a3, a0, 12
    memw
    l32i    a2, a0, 0
    l32i    a3, a0, 4
    rsr     a0, EXCSAVE_5
    rfi     5
    .size   xt_highint5, . - xt_highint5

/* The linker takes this file only if somebody asks for it: main/CMakeLists.txt has -u. */
    .global     neu_fast_off_include
    .set        neu_fast_off_include, 0
