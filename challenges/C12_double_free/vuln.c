/*
 * C12 — double-free educational path.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

int main(void) {
    char line[16];
    char *p = NULL;
    int freed = 0;
    setvbuf(stdout, NULL, _IONBF, 0);
    puts("1) alloc+free (again = double free)");
    puts("2) quit");
    printf("Choice: ");
    if (!fgets(line, sizeof(line), stdin)) return 0;
    if (line[0] != '1') return 0;
    p = malloc(64);
    if (!p) return 1;
    memset(p, 'D', 63);
