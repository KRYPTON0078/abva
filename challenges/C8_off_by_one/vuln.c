/*
 * C8 — classic off-by-one / partial overwrite educational case.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

struct frame {
    char buf[64];
    char guard;
};

void vulnerable(void) {
    struct frame f;
    f.guard = 'G';
    puts("VULN off-by-one — enter up to 65 chars conceptually:");
    /* writes 65 bytes into 64-byte buffer (off-by-one) */
    if (fgets(f.buf, 65, stdin)) {
        /* force last byte if longer line handled by fgets size */
    }
    /* also demonstrate strcpy off-by-one style via manual copy */
    {
        char src[80];
        size_t i;
        memset(src, 'O', sizeof(src));
        src[79] = '\0';
        for (i = 0; i <= 64; i++) { /* off-by-one */
            f.buf[i] = src[i];
        }
    }
    printf("guard=%c\n", f.guard);
}

int main(void) {
    setvbuf(stdout, NULL, _IONBF, 0);
    vulnerable();
    return 0;
}
