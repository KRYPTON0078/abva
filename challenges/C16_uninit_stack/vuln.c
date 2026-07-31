/*
 * C16 — uninitialized stack read toy (educational crash/info leak class).
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

void vulnerable(void) {
    char buf[64];
    /* intentionally uninitialized */
    puts("VULN uninit path — printing stack bytes (educational):");
    fwrite(buf, 1, 16, stdout);
    puts("");
    gets(buf);
