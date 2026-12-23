"""PDF text extraction: block reading order, header cleanup and deduplication."""
import re
import pymupdf

NOISE = re.compile(r"^(?:Reprint \d{4}-\d{2}|SCIENCE|SOUND|OUND|\d{1,3})$", re.I)


def _dedupe_lines(text: str) -> str:
    lines = []
    for line in map(str.strip, text.splitlines()):
        if not line or NOISE.fullmatch(line):
            continue
        # Collapse duplicated overprinted phrases and repeated lines.
        line = re.sub(r"(.{3,80}?)(?:\s+\1){2,}", r"\1", line)
        if lines and lines[-1] == line:
            continue
        lines.append(line)
    return "\n".join(lines)


def extract_pages(pdf_path: str) -> list[dict]:
    try:
        doc = pymupdf.open(pdf_path)
    except Exception as exc:
        raise ValueError("Not a valid or readable PDF") from exc
    try:
        if doc.page_count == 0:
            raise ValueError("PDF has no pages")
        result = []
        for number, page in enumerate(doc, start=1):
            middle = page.rect.width / 2
            blocks = [b for b in page.get_text("blocks") if b[6] == 0]
            # Wide title blocks are ordered with the left column.
            blocks.sort(key=lambda b: (0 if b[0] < middle - 20 else 1, round(b[1]), b[0]))
            text = _dedupe_lines("\n".join(b[4] for b in blocks))
            if text:
                result.append({"page": number, "text": text})
        if sum(len(p["text"]) for p in result) < 200:
            raise ValueError("No extractable text (scanned PDF?). OCR is not supported.")
        return result
    finally:
        doc.close()
