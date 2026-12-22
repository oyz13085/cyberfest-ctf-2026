#include <stdio.h>
#include <string.h>

char pin[8];

int main() {

    printf("Enter in your pin: ");
    fgets(pin, 7, stdin);
    pin[strcspn(pin, "\n")] = '\x00';

    if (strlen(pin) < 6) {
        puts("Haiyaa, why pin length less than 6, cmon lah-");
        return 1;
    }

    for (int i = 0; i < 6; i++) {
        if (pin[i] < 0x30 || pin[i] > 0x39) {
            puts("Haiyaa, your pin invalid mate, wonder why-");
            return 1;
        }
    }

    bool solved = false;

    if (pin[0] == '0' && pin[2] == '0') {
        if (pin[1] == '8' && pin[3] == '8') {
            if (pin[4] == '4' && pin[5] == '9') solved = true;
        }
    }

    if (solved) {
        puts("Fuiyohhh, looks like you got the pin :D");
    } else {
        puts("Haiyaaaa, why didnt you get the pin :( ");
    }

}

// gcc -o foxypin foxypin.c