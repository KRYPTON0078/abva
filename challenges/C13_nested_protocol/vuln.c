/*
 * C13 — nested length-prefix framing over stdin (no sockets).
 * outer: 4-byte LE length; inner: 2-byte LE length + body into fixed buf.
 */
#include <stdio.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

int main(void) {
    uint32_t outer = 0;
    uint16_t inner = 0;
    char buf[48];
