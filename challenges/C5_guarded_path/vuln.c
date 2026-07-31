/*
 * C5 — guarded path: unlock tokens then overflow (symbolic + RL hybrid).
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static int unlocked = 0;

void gate(void) {
    char a[32], b[32];
    puts("Gate: enter token A");
    if (!fgets(a, sizeof(a), stdin)) return;
    puts("Gate: enter token B");
    if (!fgets(b, sizeof(b), stdin)) return;
    if (strncmp(a, "OPEN", 4) == 0 && strncmp(b, "SESAME", 6) == 0) {
        unlocked = 1;
        puts("VULN unlocked");
    } else {
        puts("Denied");
    }
}

void vulnerable(void) {
    char buf[40];
    if (!unlocked) {
        puts("Still locked");
        return;
    }
    puts("Overflow zone:");
    gets(buf); /* intentional */
    printf("Data: %s\n", buf);
}

int main(void) {
    char line[16];
    setvbuf(stdout, NULL, _IONBF, 0);
    while (1) {
        puts("1) gate");
        puts("2) enter vuln");
        puts("3) quit");
        printf("Choice: ");
        if (!fgets(line, sizeof(line), stdin)) break;
        if (line[0] == '1') gate();
        else if (line[0] == '2') vulnerable();
        else if (line[0] == '3') break;
    }
    return 0;
}
