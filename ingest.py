import re
from pypdf import PdfReader


def extract_pages(file):
    reader = PdfReader(file)
    pages = []
    for number, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ""
        text = " ".join(text.split())
        if text:
            pages.append((number, text))
    return pages


def _key(text):
    # letters only, so spacing and punctuation don't matter
    return re.sub(r"[^a-z]+", " ", text.lower()).strip()


def merge_builds(pages):
    # PowerPoint "build-up" slides export as several pages, each repeating
    # the earlier text. If the next page starts with the whole previous
    # page, treat it as the same slide and keep only the fullest version.
    merged = []
    for number, text in pages:
        key = _key(text)
        if merged and merged[-1]["key"] and key.startswith(merged[-1]["key"]):
            last = merged[-1]
            last["end"] = number
            last["text"], last["key"] = text, key
        else:
            merged.append({"start": number, "end": number, "text": text, "key": key})
    return merged


def chunk_text(text, size=800, overlap=150):
    chunks = []
    start = 0
    while start < len(text):
        end = min(start + size, len(text))
        if end < len(text):
            cut = text.rfind(" ", start, end)
            if cut > start:
                end = cut
        chunks.append(text[start:end].strip())
        if end >= len(text):
            break
        start = max(end - overlap, start + 1)
        nxt = text.find(" ", start)
        if nxt != -1 and nxt < end:
            start = nxt + 1
    return chunks


def build_chunks(file, source_name):
    chunks = []
    for slide in merge_builds(extract_pages(file)):
        if slide["start"] == slide["end"]:
            label = str(slide["start"])
        else:
            label = f"{slide['start']}-{slide['end']}"
        for piece in chunk_text(slide["text"]):
            chunks.append({"source": source_name, "page": label, "text": piece})
    return chunks