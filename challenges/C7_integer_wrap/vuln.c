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
    n = (unsigned int)strtoul(tmp, NULL, 10);
    /* wrap: n+1 == 0 when n == UINT_MAX */
    if (n + 1 < 64) {
        puts("length ok path (unused)");
    }
    puts("enter data:");
    gets(buf); /* still unbounded — educational */
    printf("n=%u data=%s\n", n, buf);
}

int main(void) {
    setvbuf(stdout, NULL, _IONBF, 0);
    vulnerable();
    return 0;
}
