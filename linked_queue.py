
import ctypes
import os
import sys

# Select the correct library for the operating system
library_name = (
    "smartq_linked_queue.dll"
    if os.name == "nt"
    else "smartq_linked_queue.so"
)

DLL_PATH = os.path.join(
    os.path.dirname(__file__),
    "queue_engine",
    library_name
)

if not os.path.isfile(DLL_PATH):
    raise FileNotFoundError(
        f"Linked queue library not found: {DLL_PATH}"
    )

queue_dll = ctypes.CDLL(DLL_PATH)


class Queue(ctypes.Structure):
    _fields_ = [
        ("front", ctypes.c_void_p),
        ("rear", ctypes.c_void_p),
        ("size", ctypes.c_int)
    ]


queue_dll.initializeQueue.argtypes = [
    ctypes.POINTER(Queue)
]
queue_dll.initializeQueue.restype = None

queue_dll.enqueue.argtypes = [
    ctypes.POINTER(Queue),
    ctypes.c_char_p
]
queue_dll.enqueue.restype = ctypes.c_int

queue_dll.dequeue.argtypes = [
    ctypes.POINTER(Queue),
    ctypes.c_char_p
]
queue_dll.dequeue.restype = ctypes.c_int

queue_dll.isEmpty.argtypes = [
    ctypes.POINTER(Queue)
]
queue_dll.isEmpty.restype = ctypes.c_int

queue_dll.clearQueue.argtypes = [
    ctypes.POINTER(Queue)
]
queue_dll.clearQueue.restype = None


class LinkedQueue:

    def __init__(self):
        self.queue = Queue()
        queue_dll.initializeQueue(ctypes.byref(self.queue))

    def enqueue(self, token):
        token_bytes = token.encode("utf-8")

        return queue_dll.enqueue(
            ctypes.byref(self.queue),
            token_bytes
        )

    def dequeue(self):
        buffer = ctypes.create_string_buffer(32)

        result = queue_dll.dequeue(
            ctypes.byref(self.queue),
            buffer
        )

        if result:
            return buffer.value.decode("utf-8")

        return None

    def is_empty(self):
        return bool(
            queue_dll.isEmpty(ctypes.byref(self.queue))
        )

    def clear(self):
        queue_dll.clearQueue(ctypes.byref(self.queue))

    def rebuild(self, token_ids):
        """Rebuild the linked list using token IDs from SQLite."""
        self.clear()

        for token_id in token_ids:
            token = f"T{token_id:03d}"

            if not self.enqueue(token):
                raise RuntimeError(
                    f"Unable to add token {token} to linked queue."
                )

    def get_size(self):
        return self.queue.size

import ctypes
import os
import sys

# Select the correct library for the operating system
library_name = (
    "smartq_linked_queue.dll"
    if os.name == "nt"
    else "smartq_linked_queue.so"
)

DLL_PATH = os.path.join(
    os.path.dirname(__file__),
    "queue_engine",
    library_name
)

if not os.path.isfile(DLL_PATH):
    raise FileNotFoundError(
        f"Linked queue library not found: {DLL_PATH}"
    )

queue_dll = ctypes.CDLL(DLL_PATH)


class Queue(ctypes.Structure):
    _fields_ = [
        ("front", ctypes.c_void_p),
        ("rear", ctypes.c_void_p),
        ("size", ctypes.c_int)
    ]


queue_dll.initializeQueue.argtypes = [
    ctypes.POINTER(Queue)
]
queue_dll.initializeQueue.restype = None

queue_dll.enqueue.argtypes = [
    ctypes.POINTER(Queue),
    ctypes.c_char_p
]
queue_dll.enqueue.restype = ctypes.c_int

queue_dll.dequeue.argtypes = [
    ctypes.POINTER(Queue),
    ctypes.c_char_p
]
queue_dll.dequeue.restype = ctypes.c_int

queue_dll.isEmpty.argtypes = [
    ctypes.POINTER(Queue)
]
queue_dll.isEmpty.restype = ctypes.c_int

queue_dll.clearQueue.argtypes = [
    ctypes.POINTER(Queue)
]
queue_dll.clearQueue.restype = None


class LinkedQueue:

    def __init__(self):
        self.queue = Queue()
        queue_dll.initializeQueue(ctypes.byref(self.queue))

    def enqueue(self, token):
        token_bytes = token.encode("utf-8")

        return queue_dll.enqueue(
            ctypes.byref(self.queue),
            token_bytes
        )

    def dequeue(self):
        buffer = ctypes.create_string_buffer(32)

        result = queue_dll.dequeue(
            ctypes.byref(self.queue),
            buffer
        )

        if result:
            return buffer.value.decode("utf-8")

        return None

    def is_empty(self):
        return bool(
            queue_dll.isEmpty(ctypes.byref(self.queue))
        )

    def clear(self):
        queue_dll.clearQueue(ctypes.byref(self.queue))

    def rebuild(self, token_ids):
        """Rebuild the linked list using token IDs from SQLite."""
        self.clear()

        for token_id in token_ids:
            token = f"T{token_id:03d}"

            if not self.enqueue(token):
                raise RuntimeError(
                    f"Unable to add token {token} to linked queue."
                )

    def get_size(self):
        return self.queue.size
