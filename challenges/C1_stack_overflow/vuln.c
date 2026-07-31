/*
 * C1 — classic stack buffer overflow (educational).
 * Intentionally vulnerable: gets() into a small buffer.
 * Build: gcc -fno-stack-protector -no-pie
 */
#include <stdio.h>
#include <stdlib.h>
