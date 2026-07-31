/*
 * C9 — multi-stage menu (deeper RL path) then overflow.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static int stage = 0;

void stage1(void) {
    puts("STAGE1 ok");
    stage = 1;
}
