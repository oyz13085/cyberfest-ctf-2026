#include <stdio.h>

char message[256];

int main() {
    printf("Enter secret message: ");
    fgets(message, 255, stdin);

    for (int i = 0; i < 256; i++) {
        if (message[i] == '\x00') break;
        
        message[i] ^= 0x10;
    }

    FILE *cypherfile = fopen("message.bin", "wb");
    fprintf(cypherfile, message);
    fclose(cypherfile);
}

// gcc -o encrypt encrypt.c