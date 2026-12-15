Get by index is 9000x faster than get by scan (7.5 microseconds vs 67 milliseconds), data found by running speed_test.py

SQLite Comparison:

SQLite is about 100x faster on writes (12.5s vs 0.12s). Windows defender checks the file each time its opened, SQLite does all the writes in one batch. Write speed improved by changing KVStore design to open file only one time, now SQLite is only about 6 x faster (0.683s vs 0.12s).

Reads: essentially a tie (33 us vs 28 us)

What I built:
A key value store that appends data in an append only log file (one JSON line per write)
A hash index: a Python dict where the key maps to the byte offset of that keys latest line
get method uses seek(offset) + readline() to jump straight to the line with no scanning
delete appends a tombstone (key, null) since you can't erase lines from a log
compaction rewrites only live keys to a temp file, then swaps old file with os.replace
crash safety: on startup, a last line with no \n is treated as a half written record and truncated

How restart works:
The index lives in memory so its lost when the program stops
On startup, _load_index reads the file top to bottom and rebuilds it
Later lines overwrite earlier ones, and a tombstomb removes its key

Bugs I hit and lessons:
A deleted key came back to life after restart, _load_index ignored tombstombs instead of removing the key
Two bugs hid each other: one showed up after restart, which is why restart test matters
Windows won't replace a file that's still open ("Access is denied") so close every handle before os.replace
Two objects owning the same file causes bugs, which is why real databases lock their files

Limits of my version vs SQLite:
The whole index must fit in RAM
No range queries (e.g. all keys from "a" to "f") since a hash index has no order
No locking for multiple programs
No syncing to disk (fsync) so a crash can still lose recent writes
No sql, tables or transactions

Connection to DDIA:
My design is a simple bitcask-style log with hash index(DDIA ch 3/4)

