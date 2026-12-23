"""FastAPI app for PDF upload, RAG chat and diagram metadata."""
import tempfile
import uuid
from contextlib import asynccontextmanager

import numpy as np
from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from . import chunker, config as C, extract, images, llm, rag, store


@asynccontextmanager
async def lifespan(_app):
    C.DATA_DIR.mkdir(parents=True, exist_ok=True)
    yield


app = FastAPI(title="LumaLearn AI Tutor", version="1.0.0", lifespan=lifespan)
app.mount("/static", StaticFiles(directory=str(C.STATIC_DIR)), name="static")


def model_error(exc):
    raise HTTPException(status_code=503, detail=str(exc)) from exc


@app.get("/health")
def health():
    return {"ok": True, "fakeModels": C.FAKE_MODELS}


@app.post("/upload")
async def upload(file: UploadFile = File(...)):
    if not (file.filename or "").lower().endswith(".pdf"):
        raise HTTPException(400, "Only .pdf files are accepted")
    # Read one extra byte, so oversized uploads are rejected before further processing.
    data = await file.read(C.MAX_PDF_MB * 1024 * 1024 + 1)
    if len(data) > C.MAX_PDF_MB * 1024 * 1024:
        raise HTTPException(413, f"PDF larger than {C.MAX_PDF_MB} MB")
    if not data.startswith(b"%PDF"):
        raise HTTPException(400, "File is not a real PDF")
    with tempfile.NamedTemporaryFile(suffix=".pdf") as temporary:
        temporary.write(data)
        temporary.flush()
        try:
            pages = extract.extract_pages(temporary.name)
        except ValueError as exc:
            raise HTTPException(422, str(exc)) from exc
    chunks = chunker.chunk_pages(pages)
    if not chunks:
        raise HTTPException(422, "No usable text found")
    try:
        vectors = np.vstack([
            llm.embed(["search_document: " + c["text"] for c in chunks[i:i + 16]])
            for i in range(0, len(chunks), 16)
        ])
    except llm.ModelUnavailable as exc:
        model_error(exc)
    topic_id = uuid.uuid4().hex[:12]
    store.save(topic_id, chunks, vectors)
    return {"topicId": topic_id, "pages": len(pages), "chunks": len(chunks)}


class ChatIn(BaseModel):
    topicId: str
    question: str = Field(min_length=2, max_length=500)


@app.post("/chat")
def chat(body: ChatIn):
    question = body.question.strip()
    if not question:
        raise HTTPException(422, "Question cannot be blank")
    try:
        topic = store.load(body.topicId)
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc
    if topic is None:
        raise HTTPException(404, "Unknown topicId — upload a PDF first")
    chunks, vectors = topic
    try:
        result = rag.answer(question, chunks, vectors)
        diagram = None
        if result["grounded"]:
            items = images.load_images()
            image_vectors = images.build_image_index(items)
            diagram = images.pick_image(question, result["answer"], items, image_vectors, grounded=True)
    except llm.ModelUnavailable as exc:
        model_error(exc)
    return {
        "answer": result["answer"], "image": diagram, "sources": result["sources"],
        "debug": {"top_score": round(result["top_score"], 3)},
    }


@app.get("/images/{topic_id}")
def list_images(topic_id: str):
    try:
        topic = store.load(topic_id)
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc
    if topic is None:
        raise HTTPException(404, "Unknown topicId")
    return [{**item, "url": f"/static/images/{item['filename']}"} for item in images.load_images()]


@app.get("/{path:path}", include_in_schema=False)
def frontend(path: str):
    # Production: serve built Vite app. Development: use Vite at :5173.
    dist = C.ROOT / "frontend" / "dist"
    requested = (dist / path).resolve()
    if dist.exists() and requested.is_relative_to(dist.resolve()) and requested.is_file():
        return FileResponse(requested)
    if (dist / "index.html").exists():
        return FileResponse(dist / "index.html")
    return {"message": "Frontend not built. Run npm install && npm run dev inside frontend, then open http://localhost:5173."}
