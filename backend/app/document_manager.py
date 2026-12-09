import os
from backend.app.vector_store import collection

# Delete BM25 index
def delete_document(document_id):
    
    # Checks if this document already exists
    results = collection.get(
    where={"document_id": document_id},
    limit=1
    )
    if not results["ids"]:
        return False
    
    # Delete document chunks and embeddings from ChromaDB
    collection.delete(
        where={"document_id": document_id}
    )

    # Delete the corresponding BM25 index
    file_path = f"data/bm25/{document_id}.pkl"

    if os.path.exists(file_path):
        os.remove(file_path)

    return True