from vector_store import search

question = input("Question: ")
for r in search(question, 8):
    preview = r["text"][:90].replace("\n", " ")
    print(f"{r['score']:.2f} | {r['source']} p{r['page']} | {preview}")
    