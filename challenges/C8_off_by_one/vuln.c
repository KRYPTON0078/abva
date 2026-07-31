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
