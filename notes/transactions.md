# Transaction and ACID properties
A transaction is a group of operations that runs as one unit. Atomicity: all or nothing. Consistency: moves the database from one valid state to another. Isolation: concurrent transactions don't see each other's half-done work. Durability: committed changes survive a crash.

# Concurrency problems
Dirty read: reading data another transaction has not committed. Non-repeatable read: reading the same row twice gives different values. Phantom read: repeating a query returns new rows. Lost update: two transactions overwrite each other's change.

# Isolation levels
Read uncommitted allows dirty reads. Read committed prevents dirty reads. Repeatable read also prevents non-repeatable reads. Serializable also prevents phantoms.

# Serializability
A schedule is conflict serializable if it can be turned into a serial schedule by swapping non-conflicting operations. Test: draw the precedence graph; if it has no cycle, the schedule is conflict serializable.

# Two phase locking (2PL)
Growing phase: a transaction only acquires locks. Shrinking phase: it only releases locks. 2PL guarantees conflict serializability but can cause deadlock. Strict 2PL holds exclusive locks until commit, which avoids cascading rollback.

# Deadlock
Two or more transactions each wait for a lock the other holds. Detect it with a cycle in the wait-for graph and roll back a victim. Prevent it with wait-die or wound-wait, or by always locking in the same order.

# Recovery and write ahead logging (WAL)
The log record must reach disk before the changed data page does. After a crash, redo committed transactions and undo uncommitted ones. Checkpoints limit how much log must be read.
