"""Run: python -m scripts.calibrate path/to/Sound.pdf"""
import argparse
import numpy as np
from app import chunker, extract, llm

IN = ["How is sound produced?", "What is frequency?", "Why can't sound travel in vacuum?", "What is an echo?", "What are ultrasound uses?"]
OUT = ["Who won the cricket world cup?", "How do I bake a cake?", "What is the capital of France?", "Explain photosynthesis", "Write a python loop"]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("pdf")
    args = parser.parse_args()
    pages = extract.extract_pages(args.pdf)
    chunks = chunker.chunk_pages(pages)
    vectors = np.vstack([llm.embed(["search_document: " + c["text"] for c in chunks[i:i+16]]) for i in range(0,len(chunks),16)])
    def top(q):
        return float((vectors @ llm.embed(["search_query: " + q])[0]).max())
    inside = [top(q) for q in IN]
    outside = [top(q) for q in OUT]
    print("in-scope:", [round(x,3) for x in inside])
    print("out-of-scope:", [round(x,3) for x in outside])
    print("suggested MIN_SIM:", round((min(inside)+max(outside))/2,3))
    if min(inside) <= max(outside):
        print("WARNING: score ranges overlap; revisit extraction/chunking before changing threshold.")

if __name__ == "__main__":
    main()
