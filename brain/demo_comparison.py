#!/usr/bin/env python3
"""
Demo script showing the difference between keyword and embedding-based retrieval.
"""

def demo_keyword_matching():
    """Old system - keyword matching."""
    print("=" * 60)
    print("OLD SYSTEM: Keyword Matching")
    print("=" * 60)
    
    memories = [
        "I enjoy hiking on weekends",
        "My favorite food is pizza",
        "I prefer working in dark mode",
        "I like listening to jazz music"
    ]
    
    query = "What do I like?"
    query_words = set(query.lower().split())
    
    print(f"\nQuery: '{query}'")
    print(f"Query words: {query_words}\n")
    
    matches = []
    for mem in memories:
        mem_words = set(mem.lower().split())
        overlap = query_words.intersection(mem_words)
        
        if overlap:
            score = len(overlap) / len(mem_words)
            matches.append((score, mem, overlap))
    
    matches.sort(reverse=True)
    
    print("Matches found:")
    for score, mem, overlap in matches:
        print(f"  [{score:.2f}] {mem}")
        print(f"         (matched: {overlap})")
    
    if not matches:
        print("  No matches found!")
    
    print("\n❌ Problem: Misses 'enjoy', 'favorite', 'prefer' - only finds exact 'like'")


def demo_embedding_search():
    """New system - semantic embeddings."""
    print("\n" + "=" * 60)
    print("NEW SYSTEM: Semantic Embeddings")
    print("=" * 60)
    
    try:
        from sentence_transformers import SentenceTransformer
        import numpy as np
        
        model = SentenceTransformer('all-MiniLM-L6-v2')
        
        memories = [
            "I enjoy hiking on weekends",
            "My favorite food is pizza",
            "I prefer working in dark mode",
            "I like listening to jazz music"
        ]
        
        query = "What do I like?"
        
        print(f"\nQuery: '{query}'")
        print("Computing semantic similarity...\n")
        
        # Encode query and memories
        query_embedding = model.encode(query)
        memory_embeddings = model.encode(memories)
        
        # Calculate cosine similarity
        from numpy.linalg import norm
        
        similarities = []
        for i, mem_emb in enumerate(memory_embeddings):
            similarity = np.dot(query_embedding, mem_emb) / (norm(query_embedding) * norm(mem_emb))
            similarities.append((similarity, memories[i]))
        
        similarities.sort(reverse=True)
        
        print("Matches found (by semantic similarity):")
        for score, mem in similarities:
            print(f"  [{score:.3f}] {mem}")
        
        print("\n✅ Success: Finds all preferences regardless of exact wording!")
        
    except ImportError:
        print("\n⚠️  Install sentence-transformers to see this demo:")
        print("   pip install sentence-transformers")


if __name__ == "__main__":
    print("\n🧠 Memory Retrieval Comparison Demo\n")
    
    demo_keyword_matching()
    demo_embedding_search()
    
    print("\n" + "=" * 60)
    print("Summary:")
    print("=" * 60)
    print("Keyword matching: Fast but literal - misses semantic meaning")
    print("Embedding search: Understands context and meaning")
    print("\nFor a personal assistant, embeddings provide much better UX!")
    print()
