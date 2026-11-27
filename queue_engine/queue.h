
#ifndef QUEUE_H
#define QUEUE_H

#define TOKEN_SIZE 32

typedef struct Node {
    char token[TOKEN_SIZE];
    struct Node *next;
} Node;

typedef struct Queue {
    Node *front;
    Node *rear;
    int size;
} Queue;

void initializeQueue(Queue *q);
int isEmpty(Queue *q);
int enqueue(Queue *q, const char *token);
int dequeue(Queue *q, char *token);
void displayQueue(Queue *q);
void clearQueue(Queue *q);

#endif
