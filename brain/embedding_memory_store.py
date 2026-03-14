import json
import os
import time
import uuid
from sentence_transformers import SentenceTransformer
import chromadb

CHROMA_PATH = os.path.join(os.path.dirname(__file__), "chroma_db")

class EmbeddingMemoryStore:
    """
    Embedding-based memory storage with semantic search.
    Uses local sentence-transformers model (no API calls).
    """
    def __init__(self):
        self.model = SentenceTransformer('all-MiniLM-L6-v2')
        self.client = chromadb.PersistentClient(path=CHROMA_PATH)
        self.collection = self.client.get_or_create_collection(
            name="memories",
            metadata={"hnsw:space": "cosine"}
        )
        
        # Keep identity separate for structured access
        self.identity = {}
        self._load_identity()
    
    def _load_identity(self):
        """Load identity from JSON file."""
        identity_path = os.path.join(os.path.dirname(__file__), "identity.json")
        if os.path.exists(identity_path):
            with open(identity_path, "r") as f:
                self.identity = json.load(f)
    
    def _save_identity(self):
        """Save identity to JSON file."""
        identity_path = os.path.join(os.path.dirname(__file__), "identity.json")
        with open(identity_path, "w") as f:
            json.dump(self.identity, f, indent=4)
    
    def set_identity(self, key: str, value: str, confidence: float = 0.9):
        """Store structured identity data."""
        self.identity[key] = {
            "value": value,
            "confidence": confidence,
            "updated_at": time.time()
        }
        self._save_identity()
    
    def get_identity(self):
        """Return full identity structure."""
        return self.identity
    
    def add_memory(self, mem_type: str, content: str, confidence: float = 0.8):
        """Add memory with embedding."""
        memory_id = str(uuid.uuid4())
        embedding = self.model.encode(content).tolist()
        
        self.collection.add(
            ids=[memory_id],
            embeddings=[embedding],
            documents=[content],
            metadatas=[{
                "type": mem_type,
                "confidence": confidence,
                "timestamp": time.time()
            }]
        )
        
        return {
            "id": memory_id,
            "type": mem_type,
            "content": content,
            "confidence": confidence,
            "timestamp": time.time()
        }
    
    def retrieve(self, query: str, n_results: int = 5, mem_type: str = None):
        """Semantic search for relevant memories."""
        query_embedding = self.model.encode(query).tolist()
        
        where_filter = {"type": mem_type} if mem_type else None
        
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=n_results,
            where=where_filter
        )
        
        if not results['ids'][0]:
            return []
        
        memories = []
        for i, doc_id in enumerate(results['ids'][0]):
            memories.append({
                "id": doc_id,
                "content": results['documents'][0][i],
                "type": results['metadatas'][0][i]['type'],
                "confidence": results['metadatas'][0][i]['confidence'],
                "timestamp": results['metadatas'][0][i]['timestamp'],
                "distance": results['distances'][0][i]
            })
        
        return memories
    
    def get_memories_by_type(self, mem_type: str):
        """Get all memories of a specific type."""
        results = self.collection.get(
            where={"type": mem_type}
        )
        
        if not results['ids']:
            return []
        
        memories = []
        for i, doc_id in enumerate(results['ids']):
            memories.append({
                "id": doc_id,
                "content": results['documents'][i],
                "type": results['metadatas'][i]['type'],
                "confidence": results['metadatas'][i]['confidence'],
                "timestamp": results['metadatas'][i]['timestamp']
            })
        
        return memories
    
    def retrieve_preferences(self, min_confidence: float = 0.8):
        """Get high-confidence preferences."""
        prefs = self.get_memories_by_type("preference")
        return [p for p in prefs if p['confidence'] >= min_confidence]
    
    def retrieve_tasks(self, status: str = "pending"):
        """Get tasks (for backward compatibility)."""
        return self.get_memories_by_type("task")
    
    def get_memories(self):
        """Get all memories."""
        results = self.collection.get()
        
        if not results['ids']:
            return []
        
        memories = []
        for i, doc_id in enumerate(results['ids']):
            memories.append({
                "id": doc_id,
                "content": results['documents'][i],
                "type": results['metadatas'][i]['type'],
                "confidence": results['metadatas'][i]['confidence'],
                "timestamp": results['metadatas'][i]['timestamp']
            })
        
        return memories
