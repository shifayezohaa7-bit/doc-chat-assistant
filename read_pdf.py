
from pypdf import PdfReader

# Open the PDF file
reader = PdfReader("data/automotive_electronics_can_bus_guide.pdf")

# Find the number of pages
print("Total pages:", len(reader.pages))

# Extract text from every page
for page_number, page in enumerate(reader.pages):
    text = page.extract_text()

    print(f"\n--- Page {page_number + 1} ---")
    print(text)
