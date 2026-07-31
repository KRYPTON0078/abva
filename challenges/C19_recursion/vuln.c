/*
 * C19 — recursive overflow via unbounded recursion depth (educational).
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

void boom(int depth) {
    char pad[64];
    memset(pad, 'R', sizeof(pad));
    if (depth <= 0) {
        puts("VULN base");
        gets(pad);
        return;
    }
