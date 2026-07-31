/*
 * C3 — constrained write-what-where style interaction (educational).
 * Reads "what" and "where" as hex and writes — for classification demos.
 * Does not attempt privilege escalation; toy global only.
 */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>

static volatile uint64_t toy_slot = 0;

void do_write(void) {
