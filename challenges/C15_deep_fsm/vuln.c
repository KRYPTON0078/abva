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
        printf("state=%d\n", state);
        puts("1..5 advance / 9 quit");
        printf("Choice: ");
        if (!fgets(line, sizeof(line), stdin)) break;
        if (line[0] == '9') break;
        if (line[0] == '1' && state == 0) {
            state = 1;
            puts("STATE1");
        } else if (line[0] == '2' && state == 1) {
            state = 2;
            puts("STATE2");
        } else if (line[0] == '3' && state == 2) {
            state = 3;
            puts("STATE3");
        } else if (line[0] == '4' && state == 3) {
            state = 4;
            puts("STATE4");
        } else if (line[0] == '5' && state == 4) {
            state = 5;
            puts("STATE5 VULN");
            puts("overflow:");
            gets(buf);
            printf("data=%s\n", buf);
        } else {
            puts("invalid transition");
        }
    }
    return 0;
}
