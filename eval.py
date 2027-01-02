import time

from rag import answer

# (question, words that must appear in the answer)
# Use None when the app should REFUSE because the answer is not in the documents.
TESTS = [
    ("What is a DBC file?", ["database"]),
    ("What does a CAN message contain?", ["identifier", "data"]),
    ("What is a signal?", ["bits"]),
    ("What is a tell-tale?", ["indicator"]),
    ("wat is a tel tale", ["indicator"]),
    ("How many hours is Module 3?", ["10"]),
    ("What is the total number of instructional hours?", ["45"]),
    ("Which textbooks are recommended?", ["Alexander", "Bhattacharya", "Husain"]),
    ("What is the mode of evaluation?", ["60", "40"]),
    ("What special machines are covered in Module 4?", ["stepper", "servo", "bldc"]),
    ("What is photosynthesis?", ["light"]),
    ("What is the capital of Japan?", None),
    ("What is the baud rate of CAN?", None),
    ("Who teaches this course?", None),
]

passed = 0
total_time = 0

for question, expected in TESTS:
    start = time.time()
    reply, sources = answer(question)
    total_time += time.time() - start

    refused = reply.strip().lower().startswith("i couldn't find")

    if expected is None:
        ok = refused
    else:
        ok = not refused and all(w.lower() in reply.lower() for w in expected)

    passed += ok
    print(f"{'PASS' if ok else 'FAIL'} | {question}")
    if not ok:
        print(f"       got: {reply[:150]!r}")

    time.sleep(5)  # be gentle with the free API limits

print(f"\n{passed}/{len(TESTS)} passed ({passed / len(TESTS):.0%})")
print(f"Average answer time: {total_time / len(TESTS):.1f} seconds")