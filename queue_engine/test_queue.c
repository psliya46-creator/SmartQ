
#include <stdio.h>
#include <assert.h>
#include <string.h>
#include "queue.h"

int main() {
    Queue q;
    char servedToken[TOKEN_SIZE];

    initializeQueue(&q);

    // Test 1: Empty queue
    assert(isEmpty(&q));
    printf("Test 1 passed: Empty queue\n");

    // Test 2: Enqueue
    assert(enqueue(&q, "T001"));
    assert(enqueue(&q, "T002"));
    assert(enqueue(&q, "T003"));
    assert(q.size == 3);
    printf("Test 2 passed: Enqueue\n");

    // Test 3: FIFO order
    assert(dequeue(&q, servedToken));
    assert(strcmp(servedToken, "T001") == 0);
    printf("Test 3 passed: FIFO order\n");

    // Test 4: Queue size
    assert(q.size == 2);
    printf("Test 4 passed: Queue size\n");

    // Test 5: Dequeue remaining customers
    assert(dequeue(&q, servedToken));
    assert(strcmp(servedToken, "T002") == 0);

    assert(dequeue(&q, servedToken));
    assert(strcmp(servedToken, "T003") == 0);
    assert(isEmpty(&q));
    printf("Test 5 passed: Dequeue all customers\n");

    // Test 6: Dequeue from empty queue
    assert(!dequeue(&q, servedToken));
    printf("Test 6 passed: Empty queue protection\n");

    // Test 7: Clear queue
    assert(enqueue(&q, "T004"));
    assert(enqueue(&q, "T005"));

    clearQueue(&q);

    assert(isEmpty(&q));
    assert(q.size == 0);
    assert(q.front == NULL);
    assert(q.rear == NULL);

    printf("Test 7 passed: Clear queue\n");

    printf("\nAll tests passed successfully!\n");

    return 0;
}
