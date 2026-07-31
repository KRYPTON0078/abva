/*
 * C1 — classic stack buffer overflow (educational).
 * Intentionally vulnerable: gets() into a small buffer.
 * Build: gcc -fno-stack-protector -no-pie
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

void vulnerable(void) {
    char buf[64];
    puts("C1 stack_overflow — enter data:");
    gets(buf); /* intentional */
    printf("You said: %s\n", buf);
}

int main(void) {
    setvbuf(stdout, NULL, _IONBF, 0);
    vulnerable();
    return 0;
}
