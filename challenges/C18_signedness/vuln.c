/*
 * C18 — signedness / truncation bug leading to short stack copy.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

void vulnerable(void) {
    char buf[32];
    int n = 0;
    char tmp[32];
    puts("VULN signedness — enter count:");
    if (!fgets(tmp, sizeof(tmp), stdin)) return;
    n = atoi(tmp);
    /* negative becomes large when cast to size_t in some paths */
    puts("enter payload:");
    if (n < 0) {
        gets(buf); /* unbounded when negative */
    } else {
        fgets(buf, (n > 31 ? 31 : n) + 1, stdin);
    }
    printf("n=%d\n", n);
}

int main(void) {
    setvbuf(stdout, NULL, _IONBF, 0);
    vulnerable();
    return 0;
}
