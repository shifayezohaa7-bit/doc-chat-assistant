from section_chunker import build_section_chunks

chunks = build_section_chunks("uploads/ece1001_syllabus.pdf")
print("Total chunks:", len(chunks))

for i, c in enumerate(chunks):
    if c["page"] == 3:
        print(f"\n=== Chunk {i} (page 3, {len(c['text'])} chars) ===")
        print(c["text"])