#include <stdio.h>
#include "token.h"

int main()
{
    char token[TOKEN_SIZE];

    generateToken(token);
    printf("%s\n", token);

    generateToken(token);
    printf("%s\n", token);

    generateToken(token);
    printf("%s\n", token);

    return 0;
}