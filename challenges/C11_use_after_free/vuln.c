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
