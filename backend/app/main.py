
from backend.app.structured_chunking import (
    split_into_sections,
    classify_front_matter,
    chunk_sections
)
from backend.app.vector_store import (
    document_exists,
    store_chunks,
    search_chunks
)
from backend.app.embedding import (
    generate_embeddings
)
from backend.app.bm25_retriever import (
    get_or_create_bm25
)
import uuid
from fastapi import FastAPI, UploadFile, File
import pymupdf
import hashlib

app = FastAPI()


@app.get("/")
def home():
    return {"message": "Backend is running"}


# Upload file
@app.post("/upload")
async def upload_pdf(file: UploadFile = File(...)):
    content = await file.read()

    # 1. Generate SHA-256 hash
    document_hash = hashlib.sha256(content).hexdigest()

    # 2. Check for duplicate BEFORE processing
    if document_exists(document_hash):
        return {
            "message": "Document already exists",
            "filename": file.filename
        }

    # 3. Generate a unique document ID
    document_id = str(uuid.uuid4())

    # 4. Extract PDF content
    document = pymupdf.open(stream=content, filename="pdf")
    page_count = len(document)

    all_pages = []

    for page_number in range(page_count):
        page = document[page_number]

        page_text = page.get_text()
        page_data = page.get_text("dict")

        page_lines = []

        for block in page_data["blocks"]:

            if "lines" not in block:
                continue

            for line in block["lines"]:
                spans = line["spans"]

                line_text = "".join(
                    span["text"] for span in spans
                ).strip()

                if not line_text:
                    continue

                line_spans = []

                for span in spans:
                    line_spans.append({
                        "text": span["text"],
                        "font_size": span["size"],
                        "font": span["font"],
                        "is_bold": "Bold" in span["font"]
                    })

                page_lines.append({
                    "text": line_text,
                    "spans": line_spans,
                    "bbox": line["bbox"]
                })

        all_pages.append({
            "page_number": page_number + 1,
            "text": page_text,
            "lines": page_lines
        })

    # 5. Remove unwanted front matter
    content_pages = classify_front_matter(all_pages)

    # 6. Identify sections
    sections = split_into_sections(content_pages)

    # 7. Generate structured chunks
    chunks = chunk_sections(sections)

    # 8. Generate embeddings
    texts = [chunk["text"] for chunk in chunks]
    embeddings = generate_embeddings(texts)

    # 9. Store chunks, embeddings and metadata
    stored_chunks = store_chunks(
        chunks,
        embeddings,
        document_hash,
        document_id,
        file.filename or "uploaded.pdf"
    )
    documents = [chunk["text"] for chunk in chunks]
    bm25, chunk_ids = get_or_create_bm25(
        documents,
        stored_chunks,
        document_id
    )
    
    # Verify ChromaDB storage
    print("ChromaDB chunks:", len(stored_chunks))

# Verify BM25 index
    print("BM25 chunk IDs:", len(chunk_ids))

# Verify ID consistency
    print("IDs match:", stored_chunks == chunk_ids)

# Verify BM25 model
    print("BM25 model:", type(bm25).__name__)

    return {
        "message": "Document uploaded and stored successfully",
        "document_id": document_id,
        "filename": file.filename,
        "total_chunks": len(stored_chunks),
        "total_embeddings": len(embeddings),
        "embedding_dimensions": len(embeddings[0]) if len(embeddings) > 0 else 0
    }

# Ask Question
@app.post("/ask")
async def ask_question(question: str, document_id: str):
    
    query_embedding = generate_embeddings([question])[0]
    
    results = search_chunks(
        query_embedding,
        document_id
    )
    
    return results