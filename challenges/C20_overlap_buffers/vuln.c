/*
 * C20 — command-menu race-ish double path (single-thread educational).
 * Two overlapping buffers; second write can smash first metadata toy.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static char g1[40];
static char g2[40];

int main(void) {
    char line[16];
    setvbuf(stdout, NULL, _IONBF, 0);
    while (1) {
        puts("1) write A");
        puts("2) write B (VULN oversized)");
        puts("3) quit");
        printf("Choice: ");
        if (!fgets(line, sizeof(line), stdin)) break;
