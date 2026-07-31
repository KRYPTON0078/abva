/*
 * C6 — heap-adjacent overflow toy (educational crash classification).
 * Overflow a heap buffer into an adjacent allocation.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

int main(void) {
    char line[16];
    char *a;
    char *b;
