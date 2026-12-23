"""Sentence-aware chunking with overlap and source page/section metadata."""
import re

SENTENCE = re.compile(r"(?<=[.!?])\s+(?=[A-Z0-9(])")
HEADING = re.compile(r"^(\d{1,2}\.\d(?:\.\d)?)\s+([A-Za-z].{2,80})$")


def chunk_pages(pages, target_words=140, overlap_words=30):
    if target_words < 20 or not 0 <= overlap_words < target_words:
        raise ValueError("Invalid chunk size or overlap")
    chunks, section, buffer = [], "Introduction", []

    def flush():
        nonlocal buffer
        if not buffer:
            return
        text = " ".join(sentence for sentence, _ in buffer).strip()
        if len(text.split()) >= 15:
            chunks.append({
                "id": f"c{len(chunks):03d}",
                "text": text,
                "pages": sorted({page for _, page in buffer}),
                "section": section,
            })
        tail = []
        count = 0
        for sentence, page in reversed(buffer):
            tail.insert(0, (sentence, page))
            count += len(sentence.split())
            if count >= overlap_words:
                break
        buffer = tail

    for page in pages:
        paragraph = []
        units = []
        for line in page["text"].splitlines():
            if HEADING.fullmatch(line.strip()):
                if paragraph:
                    units.append(" ".join(paragraph))
                    paragraph = []
                units.append(("heading", line.strip()))
            else:
                paragraph.append(line.strip())
        if paragraph:
            units.append(" ".join(paragraph))
        for unit in units:
            if isinstance(unit, tuple):
                flush()
                buffer = []
                section = unit[1]
                continue
            for sentence in SENTENCE.split(unit):
                words = sentence.split()
                if not words:
                    continue
                parts = [" ".join(words[i:i + target_words]) for i in range(0, len(words), target_words)] if len(words) > target_words else [sentence.strip()]
                for part in parts:
                    buffer.append((part, page["page"]))
                    if sum(len(s.split()) for s, _ in buffer) >= target_words:
                        flush()
    flush()
    return chunks
