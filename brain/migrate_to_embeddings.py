#!/usr/bin/env python3
"""
Migration script to convert old JSON-based memories to embedding-based storage.
Run this once to upgrade your memory system.
"""
import os
import json
from memory_store import MemoryStore
from embedding_memory_store import EmbeddingMemoryStore

def migrate():
    print("🔄 Starting memory migration...")
    
    # Load old memory store
    old_store = MemoryStore()
    
    # Create new embedding store
    new_store = EmbeddingMemoryStore()
    
    # Migrate identity
    print("📝 Migrating identity...")
    old_identity = old_store.get_identity()
    for key, value_data in old_identity.items():
        new_store.set_identity(
            key=key,
            value=value_data['value'],
            confidence=value_data.get('confidence', 0.9)
        )
    print(f"   ✓ Migrated {len(old_identity)} identity fields")
    
    # Migrate memories
    print("📝 Migrating memories...")
    old_memories = old_store.get_memories()
    for mem in old_memories:
        new_store.add_memory(
            mem_type=mem['type'],
            content=mem['content'],
            confidence=mem.get('confidence', 0.8)
        )
    print(f"   ✓ Migrated {len(old_memories)} memories")
    
    # Backup old memory file
    old_path = os.path.join(os.path.dirname(__file__), "memory.json")
    backup_path = os.path.join(os.path.dirname(__file__), "memory.json.backup")
    
    if os.path.exists(old_path):
        os.rename(old_path, backup_path)
        print(f"   ✓ Backed up old memory to {backup_path}")
    
    print("✅ Migration complete!")
    print("\nNext steps:")
    print("1. Install dependencies: pip install sentence-transformers chromadb")
    print("2. Update controller.py to use EmbeddingMemoryStore")
    print("3. Test the new system")

if __name__ == "__main__":
    migrate()
