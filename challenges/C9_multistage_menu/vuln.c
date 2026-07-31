/*
 * C9 — multi-stage menu (deeper RL path) then overflow.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static int stage = 0;

void stage1(void) {
    puts("STAGE1 ok");
    stage = 1;
}

void stage2(void) {
    if (stage < 1) {
        puts("need stage1");
        return;
    }
    puts("STAGE2 ok");
    stage = 2;
}

void vulnerable(void) {
    char buf[40];
    if (stage < 2) {
        puts("need stage2");
        return;
    }
    puts("VULN overflow zone:");
    gets(buf);
    printf("data=%s\n", buf);
}

int main(void) {
    char line[16];
    setvbuf(stdout, NULL, _IONBF, 0);
    while (1) {
        puts("=== Multi Menu ===");
        puts("1) stage1");
        puts("2) stage2");
        puts("3) vuln");
        puts("4) quit");
        printf("Choice: ");
        if (!fgets(line, sizeof(line), stdin)) break;
        if (line[0] == '1') stage1();
        else if (line[0] == '2') stage2();
        else if (line[0] == '3') vulnerable();
        else if (line[0] == '4') break;
    }
    return 0;
}
