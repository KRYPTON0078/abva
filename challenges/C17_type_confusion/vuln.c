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

