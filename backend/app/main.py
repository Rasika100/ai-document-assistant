from fastapi import FastAPI, UploadFile, File
import pymupdf

app = FastAPI()

@app.get("/")
def home():
    return {"message": "Backend is running"}

# CHUNKING THE TEXT
def split_into_chunks(text, chunk_size=300, overlap=50):
    words = text.split()
    
    chunks = []
    start = 0
    
    while start < len(words):
        end = start + chunk_size
        
        chunk_words = words[start:end]
        chunk_text = " ".join(chunk_words)
        
        chunks.append(chunk_text)
        
        if end >= len(words):
            break
        
        start = end - overlap
        
    return chunks

@app.post("/upload")
async def upload_pdf(file: UploadFile = File(...)):
    content = await file.read()
    
    document = pymupdf.open(stream=content, filename="pdf")
    page_count = len(document)

# COMBINING CHUNKS WITH PAGE
    all_chunks = []
    for page_number in range(page_count):
        page = document[page_number]
        text = page.get_text()
    
        chunks = split_into_chunks(text)
        
        for chunk in chunks:
            all_chunks.append({
                "page_number": page_number + 1,
                "text": chunk
                })
    return {
        "extracted_text": all_chunks
        }
    
    