#include <stdio.h>
#include "token.h"

int generateToken(char token[TOKEN_SIZE])
{
    static int count = 0;

    count++;

    sprintf(token, "T%03d", count);

    return 1;
}