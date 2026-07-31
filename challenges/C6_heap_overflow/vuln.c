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
    setvbuf(stdout, NULL, _IONBF, 0);
    puts("1) allocate and overflow");
    puts("2) quit");
    printf("Choice: ");
    if (!fgets(line, sizeof(line), stdin)) return 0;
    if (line[0] != '1') return 0;

