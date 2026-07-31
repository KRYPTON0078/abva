/*
 * C10 — length-prefixed local protocol over stdin (no sockets).
 * Reads 4-byte LE length then body into fixed buffer (educational).
 */
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <unistd.h>

int main(void) {
    uint32_t len = 0;
    char buf[64];
