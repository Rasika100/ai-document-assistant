
from backend.app.structured_chunking import (
    split_into_sections,
    classify_front_matter
)
from fastapi import FastAPI, UploadFile, File
import pymupdf
import hashlib

app = FastAPI()


@app.get("/")
def home():
    return {"message": "Backend is running"}


@app.post("/upload")
async def upload_pdf(file: UploadFile = File(...)):
    content = await file.read()

    document_hash = hashlib.sha256(content).hexdigest()

    # Check if document already exists in database
    # if document_exists(document_hash):
    #     return {
    #         "message": "Document already exists",
    #         "filename": file.filename
    #     }

    document = pymupdf.open(stream=content, filename="pdf")
    page_count = len(document)

    all_pages = []

    for page_number in range(page_count):
        page = document[page_number]
        
         # Extract the complete plain text
        page_text = page.get_text()
        
         # Extract detailed layout and font information
        page_data = page.get_text("dict")
        
        page_lines = []

        for block in page_data["blocks"]:
            
            if "lines" not in block:
                continue
            
            for line in block["lines"]:
                spans = line["spans"]
                
                line_text = "".join(span["text"] for span in spans).strip()
                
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
    print("Total PDF pages:", len(all_pages))
    print("First page lines:", len(all_pages[0]["lines"]))


    content_pages = classify_front_matter(all_pages)

    sections = split_into_sections(content_pages)
    for section in sections[:3]:
        print("\nSection:", section["section_number"])
        print("Text:", section["text"][:300])
        print("Total sections:", len(sections))

    return {
        "message": "Section extraction test completed",
        "total_sections": len(sections)
    }
