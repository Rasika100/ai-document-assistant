

def reciprocal_rank_fusion(dense_results, bm25_results):
    
    rrf_scores = {}
    
    # Calculate dense scores
    for rank, chunk_id in enumerate(dense_results["ids"], start=1):
        
        score = 1 / (60 + rank)
         
        rrf_scores[chunk_id] = score
        
    # Calculate bm25 scores
    for rank, result in enumerate(bm25_results, start=1):
        chunk_id = result["chunk_id"]
        
        score = 1 / (60 + rank)
        
        rrf_scores[chunk_id] = rrf_scores.get(chunk_id, 0) + score
        
    # Rank them in desc order
    ranked_result = sorted(
        rrf_scores.items(),
        key=lambda item: item[1],
        reverse=True
    )    
    
    return ranked_result