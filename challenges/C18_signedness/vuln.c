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
