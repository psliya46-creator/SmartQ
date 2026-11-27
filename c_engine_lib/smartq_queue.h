#ifndef SMARTQ_QUEUE_H
#define SMARTQ_QUEUE_H

// --- C Data Structures ---

// Structure for data passed FROM Python TO C (Input Batch)
typedef struct {
    int user_id;
    int token_id;
    int status;       // 0=WAITING, 1=SERVING, 2=COMPLETED, 3=CANCELLED
    int readiness;     // 0=NOT_READY, 1=READY
    int counter;
    int priority;     // 1 (Highest Priority) to 10 (Lowest Priority)
    long long joined_at; // Unix timestamp (for aging)
    long long ready_at;  // Unix timestamp (for aging)
} C_TokenRecord;

// Structure for data returned FROM C TO Python (Output Batch)
typedef struct {
    int token_id;
    int queue_position;
    int recommended_counter; // 0 if ineligible/invalid/filtered
    float estimated_wait_time; // Calculated wait time in seconds
    float calculated_priority;
} C_ResultRecord;

// Error codes:
// 0 = Success
// 1 = Invalid count or counter
// 2 = Insufficient output capacity
// 3 = Required NULL pointer
// 4 = Invalid status or readiness
// 5 = Invalid priority
// 6 = Invalid timestamp
// 7 = Memory allocation failure or allocation-size overflow

int initialize_queue(void);

int calculate_metrics(
    const C_TokenRecord* input_array,
    int count,
    long long now_epoch,
    C_ResultRecord* output_array,
    int output_capacity
);
#endif // SMARTQ_QUEUE_H