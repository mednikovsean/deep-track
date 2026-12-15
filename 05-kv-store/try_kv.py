import os
from kv import KVStore

if os.path.exists("test.db"):
    os.remove("test.db")   # start fresh every run

# ---------- Stage 1: set and get ----------
db = KVStore("test.db")
db.set("a", "1")
db.set("a", "2")
db.set("b", "hello, world")

assert db.get("a") == "2"
assert db.get("b") == "hello, world"
assert db.get("zzz") is None
db.close()
print("Stage 1 (set/get) passed")

# ---------- Stage 2: survive a restart ----------
db = KVStore("test.db")    # a brand-new object, as if the program restarted
assert db.get("a") == "2"
assert db.get("b") == "hello, world"
print("Stage 2 (restart) passed")

# ---------- Stage 4: delete with tombstones ----------
db.delete("a")
assert db.get("a") is None
assert db.get_by_scan("a") is None
db.close()

db = KVStore("test.db")    # restart
assert db.get("a") is None              # still deleted after restart
assert db.get("b") == "hello, world"

db.set("a", "back")                     # can it come back to life?
assert db.get("a") == "back"
print("Stage 4 (delete) passed")

# ---------- Stage 5: compaction ----------
for i in range(1000):
    db.set("counter", str(i))           # lots of junk lines

before = os.path.getsize("test.db")
db.compact()
after = os.path.getsize("test.db")
print("  file size:", before, "->", after, "bytes")

assert after < before
assert db.get("counter") == "999"
assert db.get("b") == "hello, world"
assert db.get("a") == "back"
db.close()

db = KVStore("test.db")    # restart after compaction
assert db.get("counter") == "999"
assert db.get("a") == "back"
db.close()
print("Stage 5 (compaction) passed")

# ---------- Stage 6: crash safety ----------
with open("test.db", "ab") as f:
    f.write(b'["half", "wri')           # simulate a crash mid-write

db = KVStore("test.db")    # must NOT crash
assert db.get("half") is None
assert db.get("b") == "hello, world"

db.set("c", "after crash")              # writing still works
db.close()

db = KVStore("test.db")    # restart
assert db.get("c") == "after crash"
assert db.get("b") == "hello, world"
db.close()
print("Stage 6 (crash safety) passed")

print("All tests passed")