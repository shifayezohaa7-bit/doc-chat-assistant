from sentence_transformers import SentenceTransformer, util

# Load a small embedding model (downloads ~90 MB the first time)
model = SentenceTransformer("all-MiniLM-L6-v2")

sentences = [
    "A capacitor stores electrical charge.",
    "A device that holds electrical energy between two plates.",
    "A resistor limits the flow of current in a circuit.",
    "Virat Kohli scored a century in the cricket match.",
    "The batsman hit a brilliant hundred yesterday.",
    "The bowler took five wickets.",
    "Biryani is cooked with rice, spices and meat.",
    "I love eating hot dosa with chutney.",
]

# Turn every sentence into a vector
embeddings = model.encode(sentences)
print("Shape:", embeddings.shape)  # (number of sentences, vector size)
print("First 5 numbers of sentence 1:", embeddings[0][:5])

# Compare every sentence with every other sentence
scores = util.cos_sim(embeddings, embeddings)

# Collect each pair once, with its similarity score
pairs = []
for i in range(len(sentences)):
    for j in range(i + 1, len(sentences)):
        pairs.append((scores[i][j].item(), sentences[i], sentences[j]))

# Show the 5 most similar pairs
pairs.sort(reverse=True)
print("\nMost similar pairs:")
for score, s1, s2 in pairs[:5]:
    print(f"{score:.2f} | {s1}  <->  {s2}")