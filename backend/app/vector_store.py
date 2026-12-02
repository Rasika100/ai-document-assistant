import chromadb

client = chromadb.PersistentClient(
    path = "./data/chroma_db"   
)

collection = client.get_or_create_collection(
    name="documents"
)

def inspect_document_chunks(document_hash):
    results = collection.get(
        where={"document_hash": document_hash},
        include=["documents", "metadatas"]
    )

    for document, metadata in zip(
        results["documents"],
        results["metadatas"]
    ):
        if metadata["page_number"] == 15:
            print("\nPAGE:", metadata["page_number"])
            print(document)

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


def search_chunks(query_embedding, n_results=5):
    results = collection.query(
        query_embeddings=[query_embedding.tolist()],
        n_results=n_results
    ) 
    return {
        "documents": results["documents"][0],
        "metadatas": results["metadatas"][0],
        "distances": results["distances"][0]
    }
    
if __name__ == "__main__":
    inspect_document_chunks(
        "c81c65d943262d78ae01c49344323ae25840922b37e4650c99f169e57e5bd3fe"
    )