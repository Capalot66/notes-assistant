from pypdf import PdfReader


def extract_pages(file):
    """Return a list of (page_number, text) for every page that has text."""
    reader = PdfReader(file)
    pages = []
    for number, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ""
        text = " ".join(text.split())  # tidy up extra spaces and line breaks
        if text:
            pages.append((number, text))
    return pages


def chunk_text(text, size=800, overlap=150):
    """Cut text into pieces of about 'size' characters, only at word boundaries."""
    chunks = []
    start = 0
    while start < len(text):
        end = min(start + size, len(text))
        if end < len(text):
            cut = text.rfind(" ", start, end)  # last space inside the window
            if cut > start:
                end = cut
        chunks.append(text[start:end].strip())
        if end >= len(text):
            break
        start = max(end - overlap, start + 1)
        nxt = text.find(" ", start)  # begin the next chunk at the start of a word
        if nxt != -1 and nxt < end:
            start = nxt + 1
    return chunks


def build_chunks(file, source_name):
    """Turn a PDF into a list of chunks, each remembering its file and page."""
    chunks = []
    for page_number, text in extract_pages(file):
        for piece in chunk_text(text):
            chunks.append({"source": source_name, "page": page_number, "text": piece})
    return chunks