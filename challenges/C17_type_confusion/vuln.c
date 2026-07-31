/*
 * C17 — type confusion toy via union (educational classification).
 */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>

union slot {
    char buf[32];
    uint64_t as_int;
};

void vulnerable(void) {
    union slot s;
    memset(&s, 0, sizeof(s));
    puts("VULN type-confusion toy — enter data:");
    gets(s.buf);
    printf("as_int=0x%llx\n", (unsigned long long)s.as_int);
}

int main(void) {
    setvbuf(stdout, NULL, _IONBF, 0);
    vulnerable();
    return 0;
}
