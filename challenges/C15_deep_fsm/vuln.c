/*
 * C15 — deep 5-state FSM then overflow (RL stress).
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static int state = 0;

int main(void) {
    char line[16];
    char buf[40];
    setvbuf(stdout, NULL, _IONBF, 0);
    while (1) {
