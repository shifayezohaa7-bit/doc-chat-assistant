
# Step 1: Read the file
with open("sample.txt", "r", encoding="utf-8") as f:
    text = f.read()

# Step 2: Clean the text
text = text.lower()

for ch in ".,!?;:()\"'":
    text = text.replace(ch, "")

# Step 3: Split into words
words = text.split()

print("Total words:", len(words))

# Step 4: Define stop words
stop_words = ["the", "is", "a", "and", "in", "to"]

# Step 5: Count word frequency
counts = {}

for word in words:
    if word not in stop_words:
        if word in counts:
            counts[word] += 1
        else:
            counts[word] = 1

# Step 6: Find the five most common meaningful words
top5 = sorted(
    counts.items(),
    key=lambda item: item[1],
    reverse=True
)[:5]

print("Top 5 meaningful words:")

for word, count in top5:
    print(f"{word}: {count}")
