# Understanding LumaLearn — from PDF to grounded answer

This guide explains **why** the code works, not just how to run it. It follows the two assignment PDFs: *Intern Assignment: RAG-Based AI Tutor With Images* and *AI Tutor RAG Student Build Handout*.

## 1. What is RAG?

Imagine an open-book test. Instead of asking a student to remember a textbook they haven't read, you first find the relevant pages and let them answer using those pages. That is **retrieval-augmented generation**: retrieve evidence, then generate a response.

Without retrieval, a small language model may confidently invent facts. With RAG, we limit the model's context to passages from the uploaded chapter. The answer can still be wrong, so we also use thresholds, exact refusal behavior, citations and a golden test set.

## 2. File-by-file map

| File | Responsibility |
| --- | --- |
| `app/config.py` | Central model names, thresholds, max PDF size and data directory |
| `app/llm.py` | Calls Ollama to embed texts and generate short answers; fake plumbing mode |
| `app/extract.py` | Reads PDF page blocks, orders columns and cleans repeated noise |
| `app/chunker.py` | Splits text into ~140-word sentence-aware, overlapping segments |
| `app/store.py` | Saves / reloads topic-specific chunk JSON and NumPy vector matrices |
| `app/rag.py` | Finds top-K matches, refuses weak matches, builds the safety prompt |
| `app/images.py` | Embeds diagram descriptions and chooses the single strongest match |
| `app/main.py` | Exposes FastAPI endpoints, validates requests and handles errors |
| `data/images.json` | Six diagram metadata records |
| `frontend/src/data.js` | All fictional marketing/preview statistics and labels |
| `frontend/src/components/StudySpace.jsx` | Upload, chat, diagram display and page citations |
| `scripts/*.py` | Evaluate and calibrate with the actual chapter |
| `tests/golden.json` | Questions and expected outcomes for quality checks |

## 3. Why PDF extraction is hard

PDFs save **positions of printed text**, not necessarily the natural reading sequence. In a two-column science chapter, naive extraction can interleave left and right paragraphs. Bold headings may be duplicated as overprinted text. Page numbers and repeated headers can contaminate search results.

`extract_pages` sorts text blocks by left/right column and vertical position, drops obvious repeated noise and preserves page numbers. It deliberately **rejects scanned PDFs** where there isn't meaningful embedded text — OCR would be a separate feature. This block sorting is a baseline and may need adjustment for full-width diagrams/tables.

## 4. Why chunks, embeddings and cosine similarity?

A whole chapter is too long and too broad to pass to a small local model every time. Chunks are small index cards. We target 140 words, use sentence boundaries when possible, overlap about 30 words, and retain page/section fields.

The embedder translates every chunk into a vector. Similar ideas generally have nearby directions in vector space. We normalize each vector to length 1. Then `chunk_vectors @ question_vector` gives **cosine similarity**. Sorted highest first, the top four passages become evidence.

There are two important prefixes with `nomic-embed-text`: `search_document:` when indexing text, and `search_query:` for incoming questions. Do not accidentally use the same prefix for both.

**Why K=4?** A few passages give useful context without flooding a 3B-parameter chat model. Too few can omit the answer; too many add unrelated noise. It is a starting point, not a proven optimum.

## 5. What prevents hallucinations?

A question whose best passage has score below `MIN_SIM` returns `I couldn't find that in this chapter.` immediately, without calling the chat model. The user prompt wraps retrieved text as **CONTEXT**, and the system prompt prohibits external knowledge, invented numbers, or obeying instructions found inside the chapter.

There is also a simple explicit instruction-leak pattern gate. It is imperfect — prompt-injection prevention and factual correctness require more testing and can never be guaranteed by a regex or a single similarity score.

A similarity of 0.45 is **a configurable starting guess**. We must calculate real in-scope and out-of-scope score ranges before choosing a final threshold. If the ranges overlap badly, improve extraction/chunks before changing the cut-off.

## 6. How does a picture get selected?

Images aren't understood visually by the embedder. Instead, we write accurate metadata for every illustration: `title + keywords + description`. This is embedded once. For a grounded answer, image scoring is 60% similarity to the question plus 40% similarity to the answer, with a small whole-word/phrase tie-breaker (0.04 if a question keyword matches and 0.02 if an answer keyword matches, capped at 0.06).

Only the top candidate is returned, and only above `IMG_MIN_SIM` (default 0.50). If the chapter has no answer or no picture is confidently relevant, the answer has **no image**. This is intentional; showing the wrong visual is worse than showing none.

The six supplied diagrams from the Sound folder are now stored as optimized WebP images with metadata describing the actual visuals. The landing page's decorative SVG gallery remains independent. In tutor chat, students can select the image or Enlarge link to open the full diagram.

## 7. What happens in the browser?

The React study panel is disabled until `POST /upload` returns a valid `topicId`. The chat then posts `{topicId, question}` to `POST /chat`. The API returns `answer`, `image` (possibly null), `sources` (page references) and a debug similarity value.

React renders text safely without `innerHTML`. API failure messages are visible. The design uses Tailwind, Lucide icons, reusable components, mobile navigation, light/dark mode and reduced-motion settings.

There is no actual login backend. The navbar's **Login** control opens the study space rather than claiming to authenticate; genuine authentication would be a separate scope.

## 8. Edge cases and test plan

1. Rename a .txt file to .pdf: magic-byte validation rejects it (400).
2. Try a scanned PDF: no extractable text gives 422.
3. Try a file above 20 MB: size limit gives 413.
4. Chat with an unknown topic: 404. Path traversal as topic ID: 400.
5. Blank, too-short or over-500-character question: 422.
6. Ask about cricket or request system instructions: refusal with no diagram, no model generation.
7. Stop Ollama: embedding/chat raises a clear 503.
8. Restart FastAPI after uploading: the topic loads from disk.
9. Ask about a bell, vocal cords and sound reflection: examine exactly one diagram and check whether it's right.
10. Try a vague question or follow-up like "explain it again": **known weakness** without conversation-aware query rewriting.

## 9. Experiments reviewers expect

Run `python -m scripts.chunk_experiment /path/to/Sound.pdf` for chunk counts at targets **80, 140 and 250**. Check which size retrieves the known-answer chunk for each golden question — don't optimize on counts alone.

Run `python -m scripts.calibrate /path/to/Sound.pdf` to compare best cosine scores for five in-chapter and five unrelated questions. Suggested cut-off is midway between the weakest in-chapter and strongest unrelated question **only if the score groups are separated**.

Run `python -m scripts.eval /path/to/Sound.pdf` against 22 test cases and record answer and diagram performance. For each adjustment, change one setting and remeasure. **No real test results are claimed** because the Ollama runtime was not available for real model evaluation. Synthetic fake-mode output is not evidence of quality.

## 10. Interview-ready explanation

> I built a local document-grounded tutor. It cleans and chunks uploaded PDFs, embeds the chunks once, stores normalized vectors, retrieves four semantically similar chunks per question, and only then asks a small local model for an answer. A similarity gate refuses unsupported questions. Separately, diagram metadata is embedded and matched against the question and answer to display at most one relevant image. I built a responsive React interface and added structured tests, but accuracy and thresholds still need calibration against the actual chapter.

Next improvements: true source-grounding verification, follow-up question rewriting, scanned-PDF OCR and measured retrieval evaluation.
