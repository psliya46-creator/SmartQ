
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
#include "smartq_queue.h"

#define WAITING 0
#define SERVING 1
#define COMPLETED 2
#define CANCELLED 3

#define NOT_READY 0
#define READY 1

static int passed = 0;
static int failed = 0;

static void check(int condition, const char *name)
{
    if (condition) {
        printf("[PASS] %s\n", name);
        passed++;
    } else {
        printf("[FAIL] %s\n", name);
        failed++;
    }
}

static C_TokenRecord make_token(
    int id, int status, int readiness,
    int counter, int priority,
    long long ready_at)
{
    C_TokenRecord r = {0};

    r.user_id = id;
    r.token_id = id;
    r.status = status;
    r.readiness = readiness;
    r.counter = counter;
    r.priority = priority;
    r.joined_at = ready_at - 100;
    r.ready_at = ready_at;

    return r;
}

static int close_to(float a, float b)
{
    return fabsf(a - b) < 0.01f;
}

/* T1: Empty batch. */
static void test_empty_batch(void)
{
    int result = calculate_metrics(NULL, 0, 1000, NULL, 0);

    check(result == 0,
          "T1: Empty batch succeeds with NULL arrays");
}

/* T2: One unassigned eligible token. */
static void test_single_unassigned(void)
{
    C_TokenRecord input[1];
    C_ResultRecord output[1];

    input[0] = make_token(1001, WAITING, READY, 0, 5, 1000);

    int result = calculate_metrics(input, 1, 1000, output, 1);

    check(result == 0, "T2: Calculation succeeds");
    check(output[0].token_id == 1001, "T2: Token ID preserved");
    check(output[0].recommended_counter == 1,
          "T2: Empty-load tie selects counter 1");
    check(output[0].queue_position == 1,
          "T2: First queue position is 1");
    check(close_to(output[0].estimated_wait_time, 0.0f),
          "T2: No customers ahead means zero wait");
    check(close_to(output[0].calculated_priority, 600.0f),
          "T2: Priority score is correct");
}

/* T3: Ineligible tokens retain IDs and zero metrics. */
static void test_ineligible_mapping(void)
{
    C_TokenRecord input[3];
    C_ResultRecord output[3];

    input[0] = make_token(1001, CANCELLED, READY, 1, 5, 1000);
    input[1] = make_token(1002, WAITING, NOT_READY, 0, 5, 1000);
    input[2] = make_token(1003, WAITING, READY, 0, 5, 1000);

    int result = calculate_metrics(input, 3, 1000, output, 3);

    check(result == 0, "T3: Calculation succeeds");
    check(output[0].token_id == 1001,
          "T3: Cancelled token ID preserved");
    check(output[1].token_id == 1002,
          "T3: Not-ready token ID preserved");
    check(output[2].token_id == 1003,
          "T3: Eligible token ID preserved");

    check(output[0].queue_position == 0 &&
          output[0].recommended_counter == 0 &&
          close_to(output[0].estimated_wait_time, 0.0f) &&
          close_to(output[0].calculated_priority, 0.0f),
          "T3: Cancelled token metrics are zero");

    check(output[1].queue_position == 0 &&
          output[1].recommended_counter == 0 &&
          close_to(output[1].estimated_wait_time, 0.0f) &&
          close_to(output[1].calculated_priority, 0.0f),
          "T3: Not-ready token metrics are zero");

    check(output[2].recommended_counter == 1,
          "T3: Eligible token receives recommendation");
}

/* T4: Existing assignments are not reassigned. */
static void test_existing_assignment(void)
{
    C_TokenRecord input[1];
    C_ResultRecord output[1];

    input[0] = make_token(1001, WAITING, READY, 2, 5, 1000);

    int result = calculate_metrics(input, 1, 1000, output, 1);

    check(result == 0, "T4: Calculation succeeds");
    check(output[0].recommended_counter == 0,
          "T4: Existing assignment is not recommended again");
    check(output[0].queue_position == 1,
          "T4: Existing assigned token has position 1");
}

/* T5: Serving customers contribute to wait, not position. */
static void test_serving_wait(void)
{
    C_TokenRecord input[2];
    C_ResultRecord output[2];

    input[0] = make_token(1001, SERVING, READY, 1, 5, 900);
    input[1] = make_token(1002, WAITING, READY, 1, 5, 1000);

    int result = calculate_metrics(input, 2, 1000, output, 2);

    check(result == 0, "T5: Calculation succeeds");
    check(output[1].queue_position == 1,
          "T5: Serving customer does not take a queue position");
    check(close_to(output[1].estimated_wait_time, 240.0f),
          "T5: One serving customer gives 240 seconds wait");
}

/* T6: Priority formula and ordering. */
static void test_priority_order(void)
{
    C_TokenRecord input[2];
    C_ResultRecord output[2];

    input[0] = make_token(1001, WAITING, READY, 0, 1, 940);
    input[1] = make_token(1002, WAITING, READY, 0, 10, 1000);

    int result = calculate_metrics(input, 2, 1000, output, 2);

    check(result == 0, "T6: Calculation succeeds");
    check(close_to(output[0].calculated_priority, 1001.0f),
          "T6: First token priority score is correct");
    check(close_to(output[1].calculated_priority, 100.0f),
          "T6: Second token priority score is correct");
    check(output[0].recommended_counter == 1,
          "T6: Higher-priority token gets first recommendation");
    check(output[1].recommended_counter == 2,
          "T6: Temporary loads update before next recommendation");
}

/* T7: Tie-breaking by ready_at and token_id. */
static void test_tie_breaking(void)
{
    C_TokenRecord input[3];
    C_ResultRecord output[3];

    input[0] = make_token(1003, WAITING, READY, 0, 5, 900);
    input[1] = make_token(1002, WAITING, READY, 0, 5, 900);
    input[2] = make_token(1001, WAITING, READY, 0, 5, 900);

    int result = calculate_metrics(input, 3, 1000, output, 3);

    check(result == 0, "T7: Calculation succeeds");
    check(output[2].recommended_counter == 1,
          "T7: Lowest token ID wins equal-score and equal-time tie");
}

/* T8: Insufficient output capacity. */
static void test_capacity_error(void)
{
    C_TokenRecord input[2];
    C_ResultRecord output[2] = {
        {77, 77, 77, 77.0f, 77.0f}
    };

    input[0] = make_token(1001, WAITING, READY, 0, 5, 1000);
    input[1] = make_token(1002, WAITING, READY, 0, 5, 1000);

    int result = calculate_metrics(input, 2, 1000, output, 1);

    check(result == 2,
          "T8: Insufficient capacity returns error 2");
    check(output[0].token_id == 77,
          "T8: Output unchanged on capacity error");
}

/* T9: Negative count. */
static void test_negative_count(void)
{
    int result = calculate_metrics(NULL, -1, 1000, NULL, 0);

    check(result == 1, "T9: Negative count returns error 1");
}

/* T10: NULL pointers for non-empty batch. */
static void test_null_pointer(void)
{
    C_TokenRecord input[1];
    C_ResultRecord output[1];

    input[0] = make_token(1001, WAITING, READY, 0, 5, 1000);

    int a = calculate_metrics(NULL, 1, 1000, output, 1);
    int b = calculate_metrics(input, 1, 1000, NULL, 1);

    check(a == 3, "T10: NULL input returns error 3");
    check(b == 3, "T10: NULL output returns error 3");
}

/* T11: Invalid status. */
static void test_invalid_status(void)
{
    C_TokenRecord input[1];
    C_ResultRecord output[1] = {
        {77, 77, 77, 77.0f, 77.0f}
    };

    input[0] = make_token(1001, 99, READY, 0, 5, 1000);

    int result = calculate_metrics(input, 1, 1000, output, 1);

    check(result == 4, "T11: Invalid status returns error 4");
    check(output[0].token_id == 77,
          "T11: Output unchanged after invalid status");
}

/* T12: Invalid priority. */
static void test_invalid_priority(void)
{
    C_TokenRecord input[1];
    C_ResultRecord output[1];

    input[0] = make_token(1001, WAITING, READY, 0, 11, 1000);

    int result = calculate_metrics(input, 1, 1000, output, 1);

    check(result == 5, "T12: Invalid priority returns error 5");
}

/* T13: Invalid timestamp. */
static void test_invalid_timestamp(void)
{
    C_TokenRecord input[1];
    C_ResultRecord output[1];

    input[0] = make_token(1001, WAITING, READY, 0, 5, 1001);

    int result = calculate_metrics(input, 1, 1000, output, 1);

    check(result == 6, "T13: Future ready_at returns error 6");
}

/* T14: Invalid counter. */
static void test_invalid_counter(void)
{
    C_TokenRecord input[1];
    C_ResultRecord output[1];

    input[0] = make_token(1001, WAITING, READY, 3, 5, 1000);

    int result = calculate_metrics(input, 1, 1000, output, 1);

    check(result == 1, "T14: Invalid counter returns error 1");
}

/* T15: Invalid readiness. */
static void test_invalid_readiness(void)
{
    C_TokenRecord input[1];
    C_ResultRecord output[1];

    input[0] = make_token(1001, WAITING, 9, 0, 5, 1000);

    int result = calculate_metrics(input, 1, 1000, output, 1);

    check(result == 4, "T15: Invalid readiness returns error 4");
}

/* T16: Multiple customers assigned to the same counter. */
static void test_multiple_same_counter(void)
{
    C_TokenRecord input[3];
    C_ResultRecord output[3];

    input[0] = make_token(1001, WAITING, READY, 1, 5, 900);
    input[1] = make_token(1002, WAITING, READY, 1, 5, 950);
    input[2] = make_token(1003, WAITING, READY, 1, 5, 1000);

    int result = calculate_metrics(input, 3, 1000, output, 3);

    check(result == 0,
          "T16: Multiple same-counter calculation succeeds");

    check(output[0].queue_position == 1,
          "T16: First input has position 1");
    check(output[1].queue_position == 2,
          "T16: Second input has position 2");
    check(output[2].queue_position == 3,
          "T16: Third input has position 3");

    check(close_to(output[0].estimated_wait_time, 0.0f),
          "T16: First input wait is zero");
    check(close_to(output[1].estimated_wait_time, 240.0f),
          "T16: Second input wait is 240 seconds");
    check(close_to(output[2].estimated_wait_time, 480.0f),
          "T16: Third input wait is 480 seconds");
}

/* T17: Earlier ready_at wins when priority scores are equal. */
static void test_ready_time_tie_break(void)
{
    C_TokenRecord input[2];
    C_ResultRecord output[2];

    input[0] = make_token(1001, WAITING, READY, 0, 5, 9000);
    input[1] = make_token(1002, WAITING, READY, 0, 6, 3000);

    int result = calculate_metrics(input, 2, 10000, output, 2);

    check(result == 0, "T17: Equal-score tie-break calculation succeeds");
    check(output[0].recommended_counter == 2,
          "T17: Later ready_at token gets second recommendation");
    check(output[1].recommended_counter == 1,
          "T17: Earlier ready_at token wins equal-score tie");
}

/* T18: Input records must not be modified. */
static void test_input_immutability(void)
{
    C_TokenRecord input[2];
    C_TokenRecord original[2];
    C_ResultRecord output[2];

    input[0] = make_token(1001, WAITING, READY, 0, 5, 900);
    input[1] = make_token(1002, SERVING, READY, 1, 3, 800);

    original[0] = input[0];
    original[1] = input[1];

    int result = calculate_metrics(input, 2, 1000, output, 2);

    check(result == 0, "T18: Calculation succeeds");

    check(
        input[0].user_id == original[0].user_id &&
        input[0].token_id == original[0].token_id &&
        input[0].status == original[0].status &&
        input[0].readiness == original[0].readiness &&
        input[0].counter == original[0].counter &&
        input[0].priority == original[0].priority &&
        input[0].joined_at == original[0].joined_at &&
        input[0].ready_at == original[0].ready_at &&
        input[1].user_id == original[1].user_id &&
        input[1].token_id == original[1].token_id &&
        input[1].status == original[1].status &&
        input[1].readiness == original[1].readiness &&
        input[1].counter == original[1].counter &&
        input[1].priority == original[1].priority &&
        input[1].joined_at == original[1].joined_at &&
        input[1].ready_at == original[1].ready_at,
        "T18: Input records remain unchanged"
    );
}

/* T19: Serving and waiting customers contribute to estimated wait. */
static void test_multiple_serving_wait(void)
{
    C_TokenRecord input[4];
    C_ResultRecord output[4];

    input[0] = make_token(1001, SERVING, READY, 1, 5, 800);
    input[1] = make_token(1002, SERVING, READY, 1, 5, 850);
    input[2] = make_token(1003, WAITING, READY, 1, 5, 900);
    input[3] = make_token(1004, WAITING, READY, 1, 5, 950);

    int result = calculate_metrics(input, 4, 1000, output, 4);

    check(result == 0,
          "T19: Multiple serving calculation succeeds");

    check(output[2].queue_position == 1,
          "T19: First waiting token has position 1");
    check(output[3].queue_position == 2,
          "T19: Second waiting token has position 2");

    check(close_to(output[2].estimated_wait_time, 480.0f),
          "T19: First waiting token wait is 480 seconds");
    check(close_to(output[3].estimated_wait_time, 720.0f),
          "T19: Second waiting token wait is 720 seconds");
}

/* T20: Invalid current timestamp. */
static void test_invalid_now_epoch(void)
{
    C_TokenRecord input[1];
    C_ResultRecord output[1] = {
        {77, 77, 77, 77.0f, 77.0f}
    };

    input[0] = make_token(1001, WAITING, READY, 0, 5, 900);

    int result = calculate_metrics(input, 1, 0, output, 1);

    check(result == 6,
          "T20: Invalid now_epoch returns error 6");
    check(output[0].token_id == 77,
          "T20: Output unchanged after invalid now_epoch");
}

/* T21: Zero ready_at for an eligible token. */
static void test_zero_ready_at(void)
{
    C_TokenRecord input[1];
    C_ResultRecord output[1] = {
        {77, 77, 77, 77.0f, 77.0f}
    };

    input[0] = make_token(1001, WAITING, READY, 0, 5, 0);

    int result = calculate_metrics(input, 1, 1000, output, 1);

    check(result == 6,
          "T21: Zero ready_at returns error 6");
    check(output[0].token_id == 77,
          "T21: Output unchanged after invalid ready_at");
}

/* T22: Negative output capacity. */
static void test_negative_capacity(void)
{
    C_TokenRecord input[1];
    C_ResultRecord output[1];

    input[0] = make_token(1001, WAITING, READY, 0, 5, 1000);

    int result = calculate_metrics(input, 1, 1000, output, -1);

    check(result == 2,
          "T22: Negative output capacity returns error 2");
}

/* T23: Invalid priority must not modify output. */
static void test_priority_error_immutability(void)
{
    C_TokenRecord input[1];
    C_ResultRecord output[1] = {
        {77, 77, 77, 77.0f, 77.0f}
    };

    input[0] = make_token(1001, WAITING, READY, 0, 11, 1000);

    int result = calculate_metrics(input, 1, 1000, output, 1);

    check(result == 5,
          "T23: Invalid priority returns error 5");
    check(output[0].token_id == 77,
          "T23: Output unchanged after invalid priority");
}

/* T24: Empty batch succeeds even with negative capacity. */
static void test_empty_batch_negative_capacity(void)
{
    int result = calculate_metrics(NULL, 0, 1000, NULL, -1);

    check(result == 0,
          "T24: Empty batch succeeds with negative capacity");
}

int main(void)
{
    printf("====================================\n");
    printf("       SMARTQ C ENGINE TESTS\n");
    printf("====================================\n");

    test_empty_batch();
    test_single_unassigned();
    test_ineligible_mapping();
    test_existing_assignment();
    test_serving_wait();
    test_priority_order();
    test_tie_breaking();
    test_capacity_error();
    test_negative_count();
    test_null_pointer();
    test_invalid_status();
    test_invalid_priority();
    test_invalid_timestamp();
    test_invalid_counter();
    test_invalid_readiness();

    test_multiple_same_counter();
    test_ready_time_tie_break();
    test_input_immutability();
    test_multiple_serving_wait();

    test_invalid_now_epoch();
    test_zero_ready_at();
    test_negative_capacity();
    test_priority_error_immutability();
    test_empty_batch_negative_capacity();

    printf("\n====================================\n");
    printf("Tests passed: %d\n", passed);
    printf("Tests failed: %d\n", failed);
    printf("====================================\n");

    return failed == 0 ? 0 : 1;
}
