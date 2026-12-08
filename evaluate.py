"""How often does search find the right section? Run this after changing search.py."""
from search import Index, load

# Deliberately not worded the way the notes are.
TESTS = [("what is 3nf", "Third normal"), ("explain BCNF", "Boyce"),
         ("why do we normalize tables", "Anomalies"), ("what does atomicity mean", "Transaction and ACID"),
         ("difference between where and having", "WHERE and HAVING"), ("what is a dirty read", "Concurrency"),
         ("which isolation level stops phantoms", "Isolation levels"), ("what are the two phases of 2PL", "Two phase"),
         ("how to detect deadlocks", "Deadlock"), ("which index is good for range queries", "B+ tree"),
         ("how many clustered indexes can a table have", "Clustered"), ("what does a left join return", "Joins"),
         ("partial dependency", "Second normal"), ("how do I check a schedule is serializable", "Serializability"),
         ("what is a candidate key", "Keys"), ("how does the database recover after a crash", "Recovery"),
         ("what is redundancy in database design", "Anomalies"), ("what is a trigger", "Views")]
OFF_TOPIC = ["who won the cricket world cup", "how do I bake chocolate cake",
             "explain photosynthesis", "what is a linked list in java"]


def run():
    index = Index(load("notes"))
    first = top3 = 0
    for q, want in TESTS:
        found = [c.text.startswith(want) for _, c in index.search(q)]
        first += found[:1] == [True]
        top3 += any(found)
        if found[:1] != [True]:
            print("missed first place:", q)
    refused = sum(not index.search(q) for q in OFF_TOPIC)
    print(f"Right section first:     {first}/{len(TESTS)}")
    print(f"Right section in top 3:  {top3}/{len(TESTS)}")
    print(f"Off-topic refused:       {refused}/{len(OFF_TOPIC)}")
    return first, top3, refused


if __name__ == "__main__":
    run()
