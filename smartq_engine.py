
import ctypes
import time
import os
from pathlib import Path


# --------------------------------------------------
# 1. C STRUCTURE: C_TokenRecord
# Must match smartq_queue.h exactly.
# --------------------------------------------------

class CTokenRecord(ctypes.Structure):
    _fields_ = [
        ("user_id", ctypes.c_int),
        ("token_id", ctypes.c_int),
        ("status", ctypes.c_int),
        ("readiness", ctypes.c_int),
        ("counter", ctypes.c_int),
        ("priority", ctypes.c_int),
        ("joined_at", ctypes.c_longlong),
        ("ready_at", ctypes.c_longlong),
    ]


# --------------------------------------------------
# 2. C STRUCTURE: C_ResultRecord
# Must match smartq_queue.h exactly.
# --------------------------------------------------

class CResultRecord(ctypes.Structure):
    _fields_ = [
        ("token_id", ctypes.c_int),
        ("queue_position", ctypes.c_int),
        ("recommended_counter", ctypes.c_int),
        ("estimated_wait_time", ctypes.c_float),
        ("calculated_priority", ctypes.c_float),
    ]


# --------------------------------------------------
# 3. DATABASE VALUE TO C VALUE MAPPING
# --------------------------------------------------

STATUS_MAP = {
    "WAITING": 0,
    "SERVING": 1,
    "COMPLETED": 2,
    "CANCELLED": 3,
}

READINESS_MAP = {
    "NOT_READY": 0,
    "READY": 1,
}


# --------------------------------------------------
# 4. LOAD WINDOWS DLL
# --------------------------------------------------

LIBRARY_NAME = (
    "smartq_queue.dll"
    if os.name == "nt"
    else "smartq_queue.so"
)

DLL_PATH = (
    Path(__file__).resolve().parent
    / "c_engine_lib"
    / LIBRARY_NAME
)

if not DLL_PATH.is_file():
    raise FileNotFoundError(
        f"SmartQ C engine DLL not found: {DLL_PATH}"
    )

try:
    _dll = ctypes.CDLL(str(DLL_PATH))
except OSError as exc:
    raise RuntimeError(
        f"Could not load SmartQ DLL: {DLL_PATH}. "
        "Check DLL architecture and required runtime libraries."
    ) from exc


# --------------------------------------------------
# 5. DECLARE C FUNCTION SIGNATURE
# --------------------------------------------------

_calculate_metrics = _dll.calculate_metrics

_calculate_metrics.argtypes = [
    ctypes.POINTER(CTokenRecord),
    ctypes.c_int,
    ctypes.c_longlong,
    ctypes.POINTER(CResultRecord),
    ctypes.c_int,
]

_calculate_metrics.restype = ctypes.c_int


# --------------------------------------------------
# 6. ERROR CODE MESSAGES
# --------------------------------------------------

ERROR_MESSAGES = {
    1: "Invalid count, argument, or counter.",
    2: "Insufficient output capacity.",
    3: "Required NULL pointer.",
    4: "Invalid status or readiness.",
    5: "Invalid priority.",
    6: "Invalid timestamp.",
    7: "Memory allocation failure or allocation-size overflow.",
}


# --------------------------------------------------
# 7. CONVERT DATABASE ROWS TO C STRUCTURES
# --------------------------------------------------

def convert_token(row):

    status_text = str(row["status"]).upper()
    readiness_text = str(row["readiness"]).upper()

    if status_text not in STATUS_MAP:
        raise ValueError(
            f"Unknown token status: {status_text}"
        )

    if readiness_text not in READINESS_MAP:
        raise ValueError(
            f"Unknown readiness: {readiness_text}"
        )

    return CTokenRecord(
        int(row["user_id"]),
        int(row["token_id"]),
        STATUS_MAP[status_text],
        READINESS_MAP[readiness_text],
        int(row["counter"] or 0),
        int(row["priority"]),
        int(row["joined_at"]),
        int(row["ready_at"]),
    )


# --------------------------------------------------
# 8. CALCULATE QUEUE METRICS
# --------------------------------------------------

def calculate_queue_metrics(rows, now_epoch=None):

    rows = list(rows)
    count = len(rows)

    if now_epoch is None:
        now_epoch = int(time.time())

    now_epoch = int(now_epoch)

    if count == 0:
        error_code = _calculate_metrics(
            None,
            0,
            now_epoch,
            None,
            0
        )

        if error_code != 0:
            raise RuntimeError(
                ERROR_MESSAGES.get(
                    error_code,
                    f"Unknown C engine error: {error_code}"
                )
            )

        return []

    # Convert all database rows.
    input_records = [
        convert_token(row)
        for row in rows
    ]

    # Create C-compatible arrays.
    InputArray = CTokenRecord * count
    OutputArray = CResultRecord * count

    input_array = InputArray(*input_records)
    output_array = OutputArray()

    # Call the C queue engine.
    error_code = _calculate_metrics(
        input_array,
        count,
        now_epoch,
        output_array,
        count
    )

    if error_code != 0:
        raise RuntimeError(
            ERROR_MESSAGES.get(
                error_code,
                f"Unknown C engine error: {error_code}"
            )
        )

    # Convert C results into ordinary Python dictionaries.
    results = []

    for result in output_array:
        results.append({
            "token_id": result.token_id,
            "queue_position": result.queue_position,
            "recommended_counter": result.recommended_counter,
            "estimated_wait_time": result.estimated_wait_time,
            "calculated_priority": result.calculated_priority,
        })

    return results
