
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include "smartq_queue.h"

#define WAITING 0
#define SERVING 1
#define COMPLETED 2
#define CANCELLED 3

#define NOT_READY 0
#define READY 1

#define AVERAGE_BILLING_TIME 240.0

typedef struct {
    int index;
    double score;
} PriorityItem;

/* Calculate the approved priority score. */
static double get_priority_score(
    const C_TokenRecord *record,
    long long now_epoch)
{
    double elapsed =
        (double)now_epoch - (double)record->ready_at;

    return ((11.0 - (double)record->priority) * 100.0)
           + (elapsed / 60.0);
}

/* Higher score first.
   Ties: earlier ready_at, then lower token_id. */
static int comes_before(
    const PriorityItem *a,
    const PriorityItem *b,
    const C_TokenRecord *input)
{
    const C_TokenRecord *ra = &input[a->index];
    const C_TokenRecord *rb = &input[b->index];

    if (a->score != b->score)
        return a->score > b->score;

    if (ra->ready_at != rb->ready_at)
        return ra->ready_at < rb->ready_at;

    return ra->token_id < rb->token_id;
}

/* Sort eligible tokens without changing input order. */
static void sort_priority_items(
    PriorityItem *items,
    int count,
    const C_TokenRecord *input)
{
    for (int i = 1; i < count; i++) {
        PriorityItem current = items[i];
        int j = i - 1;

        while (j >= 0 &&
               comes_before(&current, &items[j], input)) {
            items[j + 1] = items[j];
            j--;
        }

        items[j + 1] = current;
    }
}

int initialize_queue(void)
{
    return 0;
}

int calculate_metrics(
    const C_TokenRecord *input_array,
    int count,
    long long now_epoch,
    C_ResultRecord *output_array,
    int output_capacity)
{
    PriorityItem *items = NULL;
    C_ResultRecord *temporary_output = NULL;

    int item_count = 0;
    int serving[3] = {0, 0, 0};
    int waiting[3] = {0, 0, 0};
    int load[3] = {0, 0, 0};

    /* Error 1: invalid count. */
    if (count < 0)
        return 1;

    /* Empty batch succeeds without accessing either array. */
    if (count == 0)
        return 0;

    /* Error 2: insufficient output capacity. */
    if (output_capacity < count)
        return 2;

    /* Error 3: required pointer is NULL. */
    if (input_array == NULL || output_array == NULL)
        return 3;

    /* Error 6: invalid current timestamp. */
    if (now_epoch <= 0)
        return 6;

    /* Validate ALL records before modifying output. */
    for (int i = 0; i < count; i++) {
        const C_TokenRecord *r = &input_array[i];

        if (r->status < WAITING || r->status > CANCELLED)
            return 4;

        if (r->readiness != NOT_READY &&
            r->readiness != READY)
            return 4;

        if (r->priority < 1 || r->priority > 10)
            return 5;

        if (r->counter < 0 || r->counter > 2)
            return 1;

        if (r->status == WAITING &&
            r->readiness == READY) {
            if (r->ready_at <= 0 ||
                r->ready_at > now_epoch)
                return 6;

            item_count++;
        }
    }

    /* Prevent allocation-size overflow. */
    if ((size_t)count > SIZE_MAX / sizeof(C_ResultRecord) ||
        (size_t)item_count > SIZE_MAX / sizeof(PriorityItem))
        return 7;

    /* Allocate temporary output so errors do not partially
       modify the caller's output array. */
    temporary_output = malloc(
        (size_t)count * sizeof(C_ResultRecord));

    if (temporary_output == NULL)
        return 7;

    if (item_count > 0) {
        items = malloc(
            (size_t)item_count * sizeof(PriorityItem));

        if (items == NULL) {
            free(temporary_output);
            return 7;
        }
    }

    /* Initialize temporary output in original input order. */
    for (int i = 0; i < count; i++) {
        temporary_output[i].token_id =
            input_array[i].token_id;

        temporary_output[i].queue_position = 0;
        temporary_output[i].recommended_counter = 0;
        temporary_output[i].estimated_wait_time = 0.0f;
        temporary_output[i].calculated_priority = 0.0f;
    }

    /* Build eligible priority list. */
    int k = 0;

    for (int i = 0; i < count; i++) {
        const C_TokenRecord *r = &input_array[i];

        if (r->status == WAITING &&
            r->readiness == READY) {
            items[k].index = i;
            items[k].score = get_priority_score(r, now_epoch);
            k++;
        }
    }

    /* Sort by score and tie-breaking rules. */
    sort_priority_items(items, item_count, input_array);

    /* Calculate existing counter loads.
       Serving and assigned WAITING+READY tokens count once. */
    for (int i = 0; i < count; i++) {
        const C_TokenRecord *r = &input_array[i];

        if (r->counter == 0)
            continue;

        if (r->status == SERVING) {
            serving[r->counter]++;
        }
        else if (r->status == WAITING &&
                 r->readiness == READY) {
            waiting[r->counter]++;
        }
    }

    for (int c = 1; c <= 2; c++)
        load[c] = serving[c] + waiting[c];

    /* Assign only unassigned eligible tokens.
       Existing assignments are never changed. */
    for (int i = 0; i < item_count; i++) {
        int index = items[i].index;
        const C_TokenRecord *r = &input_array[index];

        temporary_output[index].calculated_priority =
            (float)items[i].score;

        if (r->counter == 0) {
            int selected_counter =
                (load[1] <= load[2]) ? 1 : 2;

            temporary_output[index].recommended_counter =
                selected_counter;

            /* Update temporary load for the next recommendation. */
            load[selected_counter]++;
        }
    }

    /* Calculate positions and waiting times.
       Position counts WAITING+READY customers only.
       Wait also includes customers currently being served. */
    for (int i = 0; i < item_count; i++) {
        int index = items[i].index;
        const C_TokenRecord *r = &input_array[index];

        int counter = r->counter;

        if (counter == 0) {
            counter =
                temporary_output[index].recommended_counter;
        }

        int position = 1;
        int customers_ahead = serving[counter];

        /* Count eligible customers ahead in priority order
           on the same counter. */
        for (int j = 0; j < i; j++) {
            int previous_index = items[j].index;
            const C_TokenRecord *previous =
                &input_array[previous_index];

            int previous_counter = previous->counter;

            if (previous_counter == 0) {
                previous_counter =
                    temporary_output[previous_index]
                        .recommended_counter;
            }

            if (previous_counter == counter) {
                position++;
                customers_ahead++;
            }
        }

        temporary_output[index].queue_position = position;

        temporary_output[index].estimated_wait_time =
            (float)customers_ahead *
            (float)AVERAGE_BILLING_TIME;
    }

    /* Commit results only after successful calculation. */
    memcpy(
        output_array,
        temporary_output,
        (size_t)count * sizeof(C_ResultRecord));

    free(items);
    free(temporary_output);

    return 0;
}
