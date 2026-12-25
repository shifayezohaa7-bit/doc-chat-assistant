
from sentence_transformers import SentenceTransformer, util

# Load the embedding model
model = SentenceTransformer("all-MiniLM-L6-v2")

documents = [
    "A capacitor stores electrical charge between two plates.",
    "A resistor limits the flow of current in a circuit.",
    "An inductor stores energy in a magnetic field.",
    "A transistor can act as a switch or an amplifier.",
    "CAN bus lets microcontrollers in a vehicle talk to each other.",
    "Virat Kohli scored a century in the cricket match.",
    "The bowler took five wickets in the final over.",
    "Biryani is cooked with rice, spices and meat.",
    "Dosa is a crispy South Indian breakfast served with chutney.",
    "Python is a popular language for building AI applications.",
]

# Convert all documents into vectors once
doc_embeddings = model.encode(documents)

while True:
    query = input("\nSearch (or 'quit'): ")

    if query.lower() == "quit":
        break

    # Convert the user's query into a vector
    query_embedding = model.encode(query)

    # Calculate similarity scores
    scores = util.cos_sim(query_embedding, doc_embeddings)[0]

    # Find the three highest scores
    top = scores.topk(3)

    print("\nTop 3 results:")

    for score, idx in zip(top.values, top.indices):
        print(f"{score.item():.2f} | {documents[idx]}")
