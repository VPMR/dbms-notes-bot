# Keys
Superkey: any set of columns that identifies a row. Candidate key: a minimal superkey. Primary key: the chosen candidate key, never null. Foreign key: refers to a key in another table and enforces referential integrity.

# Joins
Inner join returns matching rows only. Left join keeps every row of the left table and fills missing matches with NULL. Full outer join keeps rows from both sides. Cross join gives every combination.

# WHERE and HAVING
WHERE filters rows before grouping. HAVING filters groups after GROUP BY, so it can use aggregates such as COUNT and SUM.

# Views and triggers
A view is a saved query that acts like a virtual table. A trigger is code the database runs automatically on insert, update or delete.

# B+ tree index
A balanced tree where all data pointers are in the leaves and the leaves are linked. Search takes O(log n), and the linked leaves make range queries fast.

# Hash index
Uses a hash function to jump to a bucket. Very fast for equality lookups, but useless for range queries.

# Clustered and non-clustered index
A clustered index decides the physical order of rows, so a table has only one. A non-clustered index is separate and points to the rows; a table can have many.
