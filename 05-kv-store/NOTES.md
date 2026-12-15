Get by index is 9000x faster than get by scan (7.5 microseconds vs 67 milliseconds), data found by running speed_test.py

SQLite Comparison:

SQLite is about 100x faster on writes (12.5s vs 0.12s). Windows defender checks the file each time its opened, SQLite does all the writes in one batch. Write speed improved by changing KVStore design to open file only one time, now SQLite is only about 6 x faster (0.683s vs 0.12s).

Reads: essentially a tie (33 us vs 28 us)
