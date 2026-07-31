/*
 * C7 — integer wrap length check leading to stack overflow (educational).
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

void vulnerable(void) {
    char buf[64];
    unsigned int n = 0;
    char tmp[32];
    puts("VULN enter length:");
    if (!fgets(tmp, sizeof(tmp), stdin)) return;
