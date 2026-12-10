from fastapi.middleware.cors import CORSMiddleware
from backend.app.structured_chunking import (
    split_into_sections,
    classify_front_matter,
    chunk_sections
)
from backend.app.vector_store import (
    document_exists,
    store_chunks,
    search_chunks,
    get_chunks_by_ids,
    list_documents
)
from backend.app.embedding import (
    generate_embeddings
)
from backend.app.bm25_retriever import (
    get_or_create_bm25,
    retrieve_bm25
)
from backend.app.rrf import (
    reciprocal_rank_fusion
)
from backend.app.reranker import (
    rerank_chunks
)
from backend.app.llm import (
    build_context,
    generate_answer
)
from backend.app.document_manager import (
    delete_document
)
import uuid
from fastapi import FastAPI, UploadFile, File
import pymupdf
import hashlib

app = FastAPI()

# Declare Frontend origin as allowed in CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://127.0.0.1:5500"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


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

    # Dense retrieval
    query_embedding = generate_embeddings([question])[0]
    dense_results = search_chunks(query_embedding, document_id)

    # BM25 retrieval
    bm25_results = retrieve_bm25(question, document_id)


    # Find RRF scores
    rrf_results = reciprocal_rank_fusion(
        dense_results,
        bm25_results
    )
    
    # Extract chunk IDs from tuple
    rrf_chunk_ids = [
        chunk_id
        for chunk_id, score in rrf_results
    ]

    # Retrieve actual text and metadata from ChromaDB
    chunks = get_chunks_by_ids(rrf_chunk_ids)

    final_results = []
    
    for chunk_id, score in rrf_results:
        if chunk_id in chunks:
            final_results.append({
            "chunk_id": chunk_id,
            "rrf_score": score,
            "text": chunks[chunk_id]["text"],
            "metadata": chunks[chunk_id]["metadata"]
        })

    # Cross encoder
    reranked_results = rerank_chunks(question, final_results)
    
    # context generation
    context = build_context(reranked_results )
    
    # Answer generation
    answer = generate_answer(question, context)
    
    return {
        "answer": answer     
    }
    
    
# Get the dropdown info for available documents
@app.get("/documents")
async def get_documents():
    
    documents = list_documents()
    
    return {"documents": documents}


# Delete selected document
@app.delete("/documents/{document_id}")
async def remove_document(document_id: str):
    
    deleted = delete_document(document_id)
    
    if not deleted:
        return {"message": "Document not found"}
    
    return {"message": "Document deleted successfully"}