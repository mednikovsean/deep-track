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