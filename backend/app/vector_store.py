import chromadb

client = chromadb.PersistentClient(
    path = "./data/chroma_db"   
)

collection = client.get_or_create_collection(
    name="documents"
)

def store_chunks(chunks, embeddings, document_hash, filename):
    
    ids = []
    documents = []
    metadatas = []
    
    for index, chunk in enumerate(chunks):
        ids.append(f"{document_hash}_{index}")
        documents.append(chunk["text"])
        metadatas.append({
            "page_number": chunk["page_number"],
            "document_hash": document_hash,
            "filename": filename
        })
        
    collection.add(
        ids=ids,
        documents=documents,
        embeddings=embeddings,
        metadatas=metadatas
    )
    
def document_exists(document_hash):
    results = collection.get(
        where={"document_hash": document_hash},
        limit=1
    )
    
    return len(results["ids"]) > 0