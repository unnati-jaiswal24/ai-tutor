"""Compare chunk sizes before deciding which fits your actual chapter."""
import argparse
from app import chunker, extract


def main():
    p=argparse.ArgumentParser()
    p.add_argument("pdf")
    args=p.parse_args()
    pages=extract.extract_pages(args.pdf)
    for n in (80,140,250):
        chunks=chunker.chunk_pages(pages,target_words=n)
        print(f"target={n}: chunks={len(chunks)}; mean_words={sum(len(x['text'].split()) for x in chunks)/max(1,len(chunks)):.1f}")
    print("For recall comparisons run retrieval against the golden questions with each target size.")

if __name__ == "__main__":
    main()
