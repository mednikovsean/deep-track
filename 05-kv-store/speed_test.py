import os
import random
from kv import KVStore
from time import perf_counter

if os.path.exists("speed.db"):
    os.remove("speed.db")

db = KVStore("speed.db")

for i in range(100_000):
    db.set(f"key{i}", f"value{i}")

total = 0
for i in range(1000):
    start = perf_counter()
    n = random.randint(0, 99_999)
    key = f"key{n}"
    db.get(key)
    elapsed = perf_counter() - start
    total+=elapsed

get_by_index_avg_time = total/1000

total = 0
for i in range(100):
    start = perf_counter()
    n = random.randint(0, 99_999)
    key = f"key{n}"
    db.get_by_scan(key)
    elapsed = perf_counter() - start
    total+=elapsed

get_by_scan_avg_time = total/100

print(f"Get by index avg time {get_by_index_avg_time}")
print(f"Get by scan avg time {get_by_scan_avg_time}")




