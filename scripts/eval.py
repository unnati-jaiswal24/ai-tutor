"""Run: python -m scripts.eval path/to/Sound.pdf — requires Ollama for real scores."""
import argparse
import json
import numpy as np
from app import chunker, extract, images, llm, rag, config as C


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("pdf")
    args = parser.parse_args()
    pages = extract.extract_pages(args.pdf)
    chunks = chunker.chunk_pages(pages)
    vectors = np.vstack([llm.embed(["search_document: " + c["text"] for c in chunks[i:i+16]]) for i in range(0,len(chunks),16)])
    items = images.load_images()
    image_vectors = images.build_image_index(items)
    gold = json.loads((C.ROOT/"tests"/"golden.json").read_text())
    answers = matching_images = 0
    for g in gold:
        r = rag.answer(g["q"], chunks, vectors)
        img = images.pick_image(g["q"],r["answer"],items,image_vectors,r["grounded"])
        answer_ok = (not r["grounded"]) if g.get("expect_refusal") else (r["grounded"] and all(w in r["answer"].lower() for w in g.get("expect_words",[])))
        image_id = img["id"] if img else None
        image_ok = image_id == g.get("expect_image")
        answers += answer_ok
        matching_images += image_ok
        print(f"{'OK' if answer_ok else 'FAIL'} answer | {'OK' if image_ok else 'FAIL'} image | {r['top_score']:.3f} | {g['q']}")
    print(f"Answers: {answers}/{len(gold)} | Images: {matching_images}/{len(gold)}")
    if C.FAKE_MODELS:
        print("WARNING: FAKE_MODELS=1 results do NOT measure model quality.")

if __name__ == "__main__":
    main()
