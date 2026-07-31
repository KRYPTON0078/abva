/*
 * C14 — canary-present contrast binary.
 * Built WITH stack protector in Makefile special rule.
 * Overflow still demonstrates canary abort path for teaching.
 */
#include <stdio.h>
#include <stdlib.h>
