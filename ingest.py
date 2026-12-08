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
    """Cut text into pieces of about `size` characters that overlap a little."""
    chunks = []
    start = 0
    while start < len(text):
        end = start + size
        chunks.append(text[start:end])
        if end >= len(text):
            break
        start = end - overlap
    return chunks


def build_chunks(file, source_name):
    """Turn a PDF into a list of chunks, each remembering its file and page."""
    chunks = []
    for page_number, text in extract_pages(file):
        for piece in chunk_text(text):
            chunks.append({"source": source_name, "page": page_number, "text": piece})
    return chunks