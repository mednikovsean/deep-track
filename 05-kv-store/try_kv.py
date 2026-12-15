import os
from kv import KVStore

if os.path.exists("test.db"):
    os.remove("test.db")   # start fresh every run

db = KVStore("test.db")
db.set("a", "1")
db.set("a", "2")
db.set("b", "hello, world")

assert db.get("a") == "2"
assert db.get("b") == "hello, world"
assert db.get("zzz") is None
print("Stage 1 passed")

db2 = KVStore("test.db")   # a brand-new object, as if the program restarted
assert db2.get("a") == "2"
assert db2.get("b") == "hello, world"
print("Stage 2 passed")

db.delete("a")
assert db.get("a") is None
assert db.get_by_scan("a") is None

db3 = KVStore("test.db")          # restart
assert db3.get("a") is None       # still deleted after restart
assert db3.get("b") == "hello, world"

db3.set("a", "back")              # can it come back to life?
assert db3.get("a") == "back"
print("Stage 3 (delete) passed")

for i in range(1000):
    db3.set("counter", str(i))          # lots of junk lines

before = os.path.getsize("test.db")
db3.compact()
after = os.path.getsize("test.db")
print(before, "->", after)

assert after < before
assert db3.get("counter") == "999"
assert db3.get("b") == "hello, world"
assert db3.get("a") == "back"

db4 = KVStore("test.db")                # restart after compaction
assert db4.get("counter") == "999"
print("Stage 4 (compaction) passed")

with open("test.db", "ab") as f:
    f.write(b'["half", "wri')            # simulate a crash mid-write

db5 = KVStore("test.db")                 # must NOT crash
assert db5.get("half") is None
assert db5.get("b") == "hello, world"

db5.set("c", "after crash")              # writing still works
db6 = KVStore("test.db")
assert db6.get("c") == "after crash"
print("Stage 5 (crash safety) passed")