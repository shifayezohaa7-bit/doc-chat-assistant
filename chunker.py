
from pypdf import PdfReader


def load_pdf(path):
    """Return a list of {page, text} for every page that has text."""
    reader = PdfReader(path)
    pages = []

    for i, page in enumerate(reader.pages):
        text = page.extract_text()

        if text:
            pages.append({"page": i + 1, "text": text})

    return pages


def chunk_text(text, chunk_size=500, overlap=100):
    """Split text into pieces that overlap."""
    if chunk_size <= 0 or overlap < 0 or overlap >= chunk_size:
        raise ValueError("Use a positive chunk size and smaller overlap.")

    chunks = []
    start = 0

    while start < len(text):
        end = start + chunk_size
        chunks.append(text[start:end])
        start += chunk_size - overlap

    return chunks


def build_chunks(path, chunk_size=500, overlap=100):
    """Load a PDF and return chunks with their page numbers."""
    all_chunks = []

    for p in load_pdf(path):
        for piece in chunk_text(p["text"], chunk_size, overlap):
            piece = piece.strip()

            if len(piece) > 50:
                all_chunks.append({
                    "text": piece,
                    "page": p["page"]
                })

    return all_chunks


if __name__ == "__main__":
    chunks = build_chunks(
        "data/automotive_electronics_can_bus_guide.pdf",
         chunk_size=500,
    overlap=100
    )

    print("Total chunks:", len(chunks))

    for i in range(min(3, len(chunks))):
        print(f"\n--- Chunk {i + 1} (page {chunks[i]['page']}) ---")
        print(chunks[i]["text"])
