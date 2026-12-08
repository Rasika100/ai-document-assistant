from sentence_transformers import CrossEncoder

model = CrossEncoder(
    "cross-encoder/ms-marco-MiniLM-L-6-v2",
    device="cpu"
)

def rerank_chunks(question, chunks):
    
    # Pairing question with each chunk
    pairs = []

    for chunk in chunks:
        pair = [question, chunk["text"]]
        pairs.append(pair)
    
    scores = model.predict(pairs)
    
    
    for chunk, score in zip(chunks, scores):
        chunk["rerank_score"] = float(score)
    
    # Rerank chunk based on scores    
    reranked_chunks = sorted(
        chunks,
        key=lambda chunk: chunk["rerank_score"],
        reverse=True
    )
    
    SCORE_THRESHOLD = -2.0
    
    filtered_chunks = [
        chunk for chunk in reranked_chunks
        if chunk["rerank_score"] >= SCORE_THRESHOLD
    ]
    
    return filtered_chunks