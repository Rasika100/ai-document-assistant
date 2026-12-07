import re
import os
import pickle
from rank_bm25 import BM25Okapi

# Converts text into lowercase tokens
def tokenize_text(text):
    tokens = re.findall(r"\b\w+\b", text.lower())
    return tokens

# Creates a tokenized corpus from document chunks
def build_corpus(documents):
    corpus = [tokenize_text(document) for document in documents]
    return corpus

# Initializes the BM25 model using the corpus
def initialize_bm25(corpus):
    bm25 = BM25Okapi(corpus)
    return bm25

# Saves the initialized BM25 model to disk
def save_bm25(bm25, chunk_ids, document_id):

    os.makedirs("data/bm25", exist_ok=True)

    file_path = f"data/bm25/{document_id}.pkl"

    with open(file_path, "wb") as file:
        pickle.dump(
            {
                "bm25": bm25,
                "chunk_ids": chunk_ids
            },
            file
        )
        
# Loads an existing BM25 model from disk
def load_bm25(document_id):

    file_path = f"data/bm25/{document_id}.pkl"

    with open(file_path, "rb") as file:
        data = pickle.load(file)

    bm25 = data["bm25"]
    chunk_ids = data["chunk_ids"]

    return bm25, chunk_ids

# Checks whether an index exists before building a new one
def get_or_create_bm25(documents, chunk_ids, document_id):
    
    file_path = f"data/bm25/{document_id}.pk1"
    
    if os.path.exists(file_path):
        return load_bm25(document_id)
    
    corpus = build_corpus(documents)
    bm25 = initialize_bm25(corpus)
    save_bm25(bm25, chunk_ids, document_id)
    
    return bm25, chunk_ids

# Retrive top scoring chunk and their scores
def retrieve_bm25(query, document_id, top_k=5):
    bm25, chunk_ids = load_bm25(document_id)
    query_tokens = tokenize_text(query)
    scores = bm25.get_scores(query_tokens)
    ranked_indices = scores.argsort()[::-1]
    top_indices = ranked_indices[:top_k]
    
    results = []
    for index in top_indices:
        # Remove non relevant chunks
        if scores[index] <= 0:
            continue
        results.append({
            "chunk_id": chunk_ids[index],
            "score": float(scores[index])
        })
        
    return results