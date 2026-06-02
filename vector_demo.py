from sentence_transformers import SentenceTransformer
import numpy as np
import faiss

# Sample documents
documents = [
    "The quick brown fox jumps over the lazy dog.",
    "Artificial intelligence and machine learning are transforming industries.",
    "Python is a great language for data science and machine learning.",
    "Vector databases store embeddings for fast similarity search.",
    "FAISS is a library for efficient similarity search and clustering of dense vectors." 
]

# Load embedding model
model = SentenceTransformer('all-MiniLM-L6-v2')

# Compute embeddings (float32)
embeddings = model.encode(documents, convert_to_numpy=True, show_progress_bar=True)
embeddings = embeddings.astype('float32')

# Build FAISS index (flat L2)
dim = embeddings.shape[1]
index = faiss.IndexFlatL2(dim)
index.add(embeddings)

# Simple metadata store
metadata = documents[:]

# Query function
def query(text, top_k=3):
    vec = model.encode([text], convert_to_numpy=True).astype('float32')
    D, I = index.search(vec, top_k)
    results = []
    for dist, idx in zip(D[0], I[0]):
        results.append({'score': float(dist), 'text': metadata[idx]})
    return results

if __name__ == '__main__':
    q = "How do vector DBs help with similarity search?"
    print(f"Query: {q}\n")
    results = query(q, top_k=3)
    for r in results:
        print(f"Score: {r['score']:.4f} — {r['text']}")
