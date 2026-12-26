
import re
from chunker import load_pdf, chunk_text

# Find numbered headings such as "1. What is a CAN Bus?"
HEADING = re.compile(r"^\d+\.\s+[A-Z]", re.MULTILINE)


def split_by_sections(text):
    starts = [m.start() for m in HEADING.finditer(text)]

    if not starts:
        return [text]

    sections = []

    if starts[0] > 0:
        sections.append(text[:starts[0]])

    for i, start in enumerate(starts):
        end = starts[i + 1] if i + 1 < len(starts) else len(text)
        sections.append(text[start:end])

    return sections


def build_section_chunks(path, max_size=1200, overlap=150):
    all_chunks = []

    for page in load_pdf(path):
        for section in split_by_sections(page["text"]):
            section = section.strip()

            if len(section) < 50:
                continue

            if len(section) > max_size:
                pieces = chunk_text(section, max_size, overlap)
            else:
                pieces = [section]

            for piece in pieces:
                all_chunks.append({
                    "text": piece.strip(),
                    "page": page["page"]
                })

    return all_chunks


if __name__ == "__main__":
    chunks = build_section_chunks(
        "data/automotive_electronics_can_bus_guide.pdf"
    )

    print("Total chunks:", len(chunks))

    for i, chunk in enumerate(chunks):
        print(
            f"\n--- Chunk {i + 1} "
            f"(page {chunk['page']}, {len(chunk['text'])} chars) ---"
        )
        print(chunk["text"][:200], "...")
