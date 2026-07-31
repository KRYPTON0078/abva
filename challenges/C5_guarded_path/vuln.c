/*
 * C5 — guarded path: unlock tokens then overflow (symbolic + RL hybrid).
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static int unlocked = 0;

void gate(void) {
    char a[32], b[32];
    puts("Gate: enter token A");
    if (!fgets(a, sizeof(a), stdin)) return;
    puts("Gate: enter token B");
