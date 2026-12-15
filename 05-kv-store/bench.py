import os
import random
import sqlite3
from time import perf_counter
from kv import KVStore

N = 100_000      # how many keys to write
READS = 1000     # how many random reads to time

# Pick the random keys once, so both databases read the exact same keys
read_numbers = [random.randint(0, N - 1) for _ in range(READS)]


# ---------- Your KVStore ----------
if os.path.exists("bench_kv.db"):
    os.remove("bench_kv.db")
db = KVStore("bench_kv.db")

start = perf_counter()
for i in range(N):
    db.set(f"key{i}", f"value{i}")
kv_write_time = perf_counter() - start

total = 0
for n in read_numbers:
    key = f"key{n}"
    start = perf_counter()
    value = db.get(key)
    total += perf_counter() - start
    assert value == f"value{n}"
kv_read_avg = total / READS


# ---------- SQLite ----------
if os.path.exists("bench_sqlite.db"):
    os.remove("bench_sqlite.db")
conn = sqlite3.connect("bench_sqlite.db")
conn.execute("CREATE TABLE kv (key TEXT PRIMARY KEY, value TEXT)")

start = perf_counter()
rows = [(f"key{i}", f"value{i}") for i in range(N)]
conn.executemany("INSERT OR REPLACE INTO kv VALUES (?, ?)", rows)
conn.commit()                                  # one transaction for all rows
sqlite_write_time = perf_counter() - start

total = 0
for n in read_numbers:
    key = f"key{n}"
    start = perf_counter()
    row = conn.execute("SELECT value FROM kv WHERE key = ?", (key,)).fetchone()
    total += perf_counter() - start
    assert row[0] == f"value{n}"
sqlite_read_avg = total / READS
conn.close()


# ---------- Results ----------
print(f"{'':10} {'write 100K (s)':>15} {'avg read (us)':>15}")
print(f"{'KVStore':10} {kv_write_time:>15.3f} {kv_read_avg * 1_000_000:>15.1f}")
print(f"{'SQLite':10} {sqlite_write_time:>15.3f} {sqlite_read_avg * 1_000_000:>15.1f}")