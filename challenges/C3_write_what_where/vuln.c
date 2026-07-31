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
    char what_s[32], where_s[32];
    unsigned long what = 0, where = 0;
    puts("VULN write-what-where toy");
    printf("what (hex): ");
    if (!fgets(what_s, sizeof(what_s), stdin)) return;
    printf("where (hex): ");
    if (!fgets(where_s, sizeof(where_s), stdin)) return;
    what = strtoul(what_s, NULL, 16);
    where = strtoul(where_s, NULL, 16);
    /* Only allow write into toy_slot address for safety in this educational binary */
    if (where == (unsigned long)&toy_slot) {
        toy_slot = what;
        printf("Wrote 0x%lx into toy_slot\n", what);
    } else {
        printf("Refused write to 0x%lx (only toy_slot allowed)\n", where);
        /* Still mark interaction for detectors */
        puts("WRITE_ATTEMPT");
    }
}

int main(void) {
    char line[16];
    setvbuf(stdout, NULL, _IONBF, 0);
    puts("1) attempt write");
    puts("2) quit");
    printf("Choice: ");
    if (!fgets(line, sizeof(line), stdin)) return 0;
    if (line[0] == '1') do_write();
    printf("toy_slot=%llu\n", (unsigned long long)toy_slot);
    return 0;
}
