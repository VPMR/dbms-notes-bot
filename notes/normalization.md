# Functional dependency
A functional dependency X → Y means that rows with the same value of X always have the same value of Y. Example: roll_number → student_name.

# Anomalies and why we normalize
Bad table design repeats data. Insertion anomaly: you can't add a fact without adding an unrelated one. Update anomaly: the same fact must be changed in many rows. Deletion anomaly: deleting one fact loses another. Normalization splits tables to remove this redundancy.

# First normal form (1NF)
Every cell holds a single atomic value. No repeating groups or lists inside a cell.

# Second normal form (2NF)
In 1NF, and no partial dependency: no non-prime attribute depends on only part of a candidate key. Only a problem when the key is composite.

# Third normal form (3NF)
In 2NF, and no transitive dependency: a non-prime attribute must not depend on another non-prime attribute. Example: roll → dept and dept → hod makes hod transitively dependent on roll.

# Boyce Codd normal form (BCNF)
Stricter than 3NF: for every non-trivial dependency X → Y, X must be a superkey. A BCNF decomposition is always possible losslessly, but may not preserve all dependencies.
