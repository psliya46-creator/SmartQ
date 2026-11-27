
from linked_queue import LinkedQueue

q = LinkedQueue()

# Simulate active SmartQ tokens from SQLite
active_tokens = [101, 102, 103]

q.rebuild(active_tokens)

print("Queue size:", q.get_size())
print("First token:", q.dequeue())
print("Second token:", q.dequeue())
print("Third token:", q.dequeue())
print("Queue empty:", q.is_empty())
