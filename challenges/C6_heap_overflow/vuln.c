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

    a = malloc(32);
    b = malloc(32);
    if (!a || !b) return 1;
    memset(a, 'A', 32);
    memset(b, 'B', 32);
    puts("VULN heap path — enter data:");
    gets(a); /* intentional overflow into adjacent chunk metadata/data */
    printf("b[0]=%c\n", b[0]);
    free(b);
    free(a);
    return 0;
}
