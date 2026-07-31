/*
 * C4 — format string vulnerability (educational).
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

int main(void) {
    char buf[128];
    setvbuf(stdout, NULL, _IONBF, 0);
    puts("C4 format_string — enter format:");
    if (!fgets(buf, sizeof(buf), stdin)) return 0;
    printf(buf); /* intentional format-string bug */
    puts("");
    return 0;
}
