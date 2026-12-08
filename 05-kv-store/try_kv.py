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