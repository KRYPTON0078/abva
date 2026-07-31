/*
 * C11 — use-after-free toy (educational classification only).
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

int main(void) {
    char line[16];
    char *p = NULL;
    setvbuf(stdout, NULL, _IONBF, 0);
    while (1) {
        puts("1) ALLOC");
        puts("2) FREE");
        puts("3) USE (UAF)");
        puts("4) quit");
        printf("Choice: ");
        if (!fgets(line, sizeof(line), stdin)) break;
        if (line[0] == '1') {
            p = malloc(32);
            if (p) {
                memset(p, 'A', 31);
                p[31] = '\0';
                puts("ALLOC ok");
            }
        } else if (line[0] == '2') {
            free(p);
            puts("FREE ok");
            /* dangling on purpose */
        } else if (line[0] == '3') {
            puts("VULN UAF path");
            if (p) {
                printf("data=%s\n", p); /* use-after-free toy */
            }
        } else if (line[0] == '4') {
            break;
        }
    }
    return 0;
}
