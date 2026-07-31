/*
 * C14 — canary-present contrast binary.
 * Built WITH stack protector in Makefile special rule.
 * Overflow still demonstrates canary abort path for teaching.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

void vulnerable(void) {
    char buf[64];
    puts("VULN canary contrast — enter data:");
    gets(buf);
    printf("hi %s\n", buf);
}

int main(void) {
    setvbuf(stdout, NULL, _IONBF, 0);
    vulnerable();
    return 0;
}
