/*
 * C13 — nested length-prefix framing over stdin (no sockets).
 * outer: 4-byte LE length; inner: 2-byte LE length + body into fixed buf.
 */
#include <stdio.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

int main(void) {
    uint32_t outer = 0;
    uint16_t inner = 0;
    char buf[48];
    char *tmp;
    ssize_t n;
    setvbuf(stdout, NULL, _IONBF, 0);
    puts("VULN nested protocol");
    n = read(0, &outer, sizeof(outer));
    if (n != (ssize_t)sizeof(outer) || outer < 2 || outer > 4096) return 1;
    tmp = malloc(outer);
    if (!tmp) return 1;
    n = read(0, tmp, outer);
    if (n <= 2) {
        free(tmp);
        return 1;
    }
    memcpy(&inner, tmp, sizeof(inner));
    /* trusts inner length */
    memcpy(buf, tmp + 2, inner); /* may overflow buf */
    free(tmp);
    puts("done");
    return 0;
}
