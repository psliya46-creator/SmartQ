
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "queue.h"

void initializeQueue(Queue *q) {
    q->front = NULL;
    q->rear = NULL;
    q->size = 0;
}

int isEmpty(Queue *q) {
    return q == NULL || q->front == NULL;
}

int enqueue(Queue *q, const char *token) {

    if (q == NULL || token == NULL || strlen(token) >= TOKEN_SIZE) {
        return 0;
    }

    Node *newNode = (Node *)malloc(sizeof(Node));

    if (newNode == NULL) {
        return 0;
    }

    strcpy(newNode->token, token);
    newNode->next = NULL;

    if (isEmpty(q)) {
        q->front = newNode;
        q->rear = newNode;
    }
    else {
        q->rear->next = newNode;
        q->rear = newNode;
    }

    q->size++;
    return 1;
}

int dequeue(Queue *q, char *token) {

    if (q == NULL || token == NULL || isEmpty(q)) {
        return 0;
    }

    Node *temp = q->front;

    strcpy(token, temp->token);

    q->front = q->front->next;

    if (q->front == NULL) {
        q->rear = NULL;
    }

    free(temp);
    q->size--;

    return 1;
}

void displayQueue(Queue *q) {

    if (q == NULL || isEmpty(q)) {
        printf("Queue is empty!\n");
        return;
    }

    Node *temp = q->front;

    printf("\nCurrent Queue:\n");

    while (temp != NULL) {
        printf("%s", temp->token);

        if (temp->next != NULL) {
            printf(" -> ");
        }

        temp = temp->next;
    }

    printf("\n");
}

void clearQueue(Queue *q) {

    if (q == NULL) {
        return;
    }

    Node *temp;

    while (q->front != NULL) {
        temp = q->front;
        q->front = q->front->next;
        free(temp);
    }

    q->rear = NULL;
    q->size = 0;
}
