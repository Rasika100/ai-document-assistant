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

    return ids

    
def document_exists(document_hash):
    results = collection.get(
        where={"document_hash": document_hash},
        limit=1
    )
    
    return len(results["ids"]) > 0


def search_chunks(query_embedding,document_id, n_results=5): 
    DISTANCE_THRESHOLD = 1.3
    results = collection.query(
        query_embeddings=[query_embedding.tolist()],
        n_results=n_results,
        where={"document_id": document_id}
    ) 
    
    filtered_ids = []
    filtered_documents = []
    filtered_metadatas = []
    filtered_distances = []
    
    for chunk_id, document, metadata, distance in zip(
        results["ids"][0],
        results["documents"][0],
        results["metadatas"][0],
        results["distances"][0]
    ):
        if distance <= DISTANCE_THRESHOLD:
            filtered_ids.append(chunk_id)
            filtered_documents.append(document)
            filtered_metadatas.append(metadata)
            filtered_distances.append(distance)
    
    return {
        "ids": filtered_ids,
        "documents": filtered_documents,
        "metadatas": filtered_metadatas,
        "distances": filtered_distances
    }
    

def get_document_chunks(document_id):
    results = collection.get(
        where={"document_id": document_id},
        include=["documents", "metadatas"]
    ) 
    return results

# Get the data from chromadb using chunk id got from bm25 result
def get_chunks_by_ids(chunk_ids):
    
    results = collection.get(
        ids=chunk_ids,
        include=["documents","metadatas"]
    )
    chunks = {}
    for index, chunk_ids in enumerate(results["ids"]):
        chunks[chunk_ids] = {
            "text": results["documents"][index],
            "metadata": results["metadatas"][index]
        }
    return chunks

# Display existing documents
def list_documents():

    results = collection.get(
        include=["metadatas"]
    )

    documents = {}

    for metadata in results["metadatas"]:

        document_id = metadata["document_id"]
        filename = metadata["filename"]

        if document_id not in documents:
            documents[document_id] = {
                "document_id": document_id,
                "filename": filename
            }

    return list(documents.values())