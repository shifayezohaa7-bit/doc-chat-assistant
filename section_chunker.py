import re

from chunker import load_pdf

# Pages are joined into one text, with a marker line at the start of each page,
# so a section can continue across a page break.
PAGE_MARK = re.compile(r"\x01(\d+)\x01\n?")

# A line that starts a new section:
#   "4. What is a DBC file?"   (short numbered heading: no commas, and the
#                               next line does not continue the sentence)
#   "Module No. 3 AC Circuit ..."
#   "Text Books", "References", "Mode of Evaluation"
HEADING = re.compile(
    r"^(?:\d+\.[ \t]+[A-Z][^\n,]{0,60}$(?!\n[a-z])"
    r"|Module No\.\s*\d+|TOTAL\s+HOURS|Text Books|References|Mode of Evaluation)",
    re.MULTILINE,
)

MIN_SIZE = 30  # sections shorter than this get merged with the next one


def split_by_sections(text):
    """Return [(offset, section_text), ...] split at headings."""
    starts = [m.start() for m in HEADING.finditer(text)]
    if not starts:
        return [(0, text)]

    sections = []
    if starts[0] > 0:  # anything before the first heading (e.g. a title)
        sections.append((0, text[: starts[0]]))
    for i, s in enumerate(starts):
        end = starts[i + 1] if i + 1 < len(starts) else len(text)
        sections.append((s, text[s:end]))
    return sections


def merge_small(sections, min_size=MIN_SIZE):
    """Join tiny sections (like single list items) onto the next one."""
    merged, buf_offset, buffer = [], 0, ""
    for offset, s in sections:
        s = s.strip()
        if not s:
            continue
        if not buffer:
            buf_offset = offset
        buffer = f"{buffer}\n{s}" if buffer else s
        if len(buffer) >= min_size:
            merged.append((buf_offset, buffer))
            buffer = ""
    if buffer:  # leftover at the end joins the last section
        if merged:
            off, txt = merged[-1]
            merged[-1] = (off, txt + "\n" + buffer)
        else:
            merged.append((buf_offset, buffer))
    return merged


def build_section_chunks(path, max_size=1200, overlap=150):
    pages = load_pdf(path)
    if not pages:
        return []

    # join all pages, remembering where each page starts
    text, marks = "", []
    for p in pages:
        marks.append((len(text), p["page"]))
        text += f"\x01{p['page']}\x01\n{p['text']}\n"

    def page_at(offset):
        page = marks[0][1]
        for off, number in marks:
            if off <= offset:
                page = number
            else:
                break
        return page

    chunks = []
    step = max_size - overlap
    for offset, section in merge_small(split_by_sections(text)):
        if len(section) <= max_size:
            windows = [(offset, section)]
        else:  # very long section: fixed-size pieces with overlap
            windows = [
                (offset + i, section[i : i + max_size])
                for i in range(0, len(section), step)
            ]
        for off, piece in windows:
            clean = PAGE_MARK.sub("", piece).strip()
            if len(clean) < 25:
                continue
            chunks.append({"text": clean, "page": page_at(off)})
    return chunks