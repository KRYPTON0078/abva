/*
 * C10 — length-prefixed local protocol over stdin (no sockets).
 * Reads 4-byte LE length then body into fixed buffer (educational).
 */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <unistd.h>

int main(void) {
    uint32_t len = 0;
    char buf[64];
    ssize_t n;
    setvbuf(stdout, NULL, _IONBF, 0);
    puts("VULN length-prefixed protocol — send len(4 LE) + body");
    n = read(0, &len, sizeof(len));
    if (n != (ssize_t)sizeof(len)) return 1;
    /* trusts attacker-controlled length */
    if (len > 0) {
        n = read(0, buf, len); /* may overflow buf */
        (void)n;
    }
    puts("done");
    return 0;
}
