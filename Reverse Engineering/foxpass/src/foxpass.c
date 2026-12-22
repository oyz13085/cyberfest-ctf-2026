#include <stdio.h>
#include <string.h>

char password[] = "CF26{D1d_y0u_us3_5tr1ngs_0r_a_d3comp1ler_b3_h0n3st}";
char input[256];

int main() {

    printf("Tell me the password: ");
    fgets(input, 255, stdin);

    input[strcspn(input, "\n")] = 0;

    if (strcmp(password, input) == 0) {
        puts("Success, looks like you got the flag ;3");
    }
}

// gcc -o foxpass foxpass.c