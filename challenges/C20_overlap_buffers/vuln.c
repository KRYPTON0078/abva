/*
 * C20 — command-menu race-ish double path (single-thread educational).
 * Two overlapping buffers; second write can smash first metadata toy.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
