import chromadb

client = chromadb.PersistentClient(
    path = "./data/chroma_db"   
)

# opens the documents collection or creates it if it doesn't exist
collection = client.get_or_create_collection(
    name="documents"
)

        
def store_chunks(chunks, embeddings, document_hash, document_id, filename):

    ids = []
    documents = []
    metadatas = []

    for index, chunk in enumerate(chunks):

        ids.append(f"{document_hash}_{index}")
        documents.append(chunk["text"])

        metadatas.append({
            "document_id": document_id,
            "document_hash": document_hash,
            "filename": filename,
            "section_number": chunk["section_number"],
            "section_title": chunk["section_title"],
            "parent_section": chunk["parent_section"] or "",
            "level": chunk["level"],
            "page_numbers": ",".join(
                str(page) for page in chunk["page_numbers"]
            )
        })

    collection.add(
        ids=ids,
        documents=documents,
        embeddings=embeddings,
        metadatas=metadatas
    )

    return len(ids)

    
def document_exists(document_hash):
    results = collection.get(
        where={"document_hash": document_hash},
        limit=1
    )
    
    return len(results["ids"]) > 0


def search_chunks(query_embedding,document_id, n_results=5):
    results = collection.query(
        query_embeddings=[query_embedding.tolist()],
        n_results=n_results,
        where={"document_id": document_id}
    ) 
    return {
        "documents": results["documents"][0],
        "metadatas": results["metadatas"][0],
        "distances": results["distances"][0]
    }
    

    
