/*
 * C2 — menu-driven overflow (RL-friendly).
 * Vulnerable path behind menu option 2.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

void safe_echo(void) {
    char buf[64];
    puts("Safe echo:");
    if (fgets(buf, sizeof(buf), stdin)) {
        printf("Echo: %s", buf);
    }
}

void vulnerable(void) {
    char buf[32];
    puts("VULN path — enter overflow data:");
    gets(buf); /* intentional */
    printf("Got: %s\n", buf);
}

void show_menu(void) {
    puts("=== Menu ===");
    puts("1) Safe echo");
    puts("2) Advanced (vuln)");
    puts("3) Quit");
    printf("Choice: ");
}

int main(void) {
    char line[16];
    setvbuf(stdout, NULL, _IONBF, 0);
    while (1) {
        show_menu();
        if (!fgets(line, sizeof(line), stdin)) break;
        if (line[0] == '1') safe_echo();
        else if (line[0] == '2') vulnerable();
        else if (line[0] == '3') break;
        else puts("Unknown");
    }
    return 0;
}
