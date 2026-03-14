#!/usr/bin/env python3
"""
Test script for the new embedding-based memory system.
Run this to verify the upgrade worked correctly.
"""
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

def test_embedding_store():
    """Test basic embedding store operations."""
    print("🧪 Testing EmbeddingMemoryStore...")
    
    try:
        from brain.embedding_memory_store import EmbeddingMemoryStore
        
        store = EmbeddingMemoryStore()
        
        # Test 1: Add memories
        print("\n1. Adding test memories...")
        store.add_memory("preference", "I enjoy hiking on weekends", 0.9)
        store.add_memory("preference", "My favorite food is pizza", 0.85)
        store.add_memory("fact", "I work as a software engineer", 0.95)
        store.add_memory("goal", "I want to learn machine learning", 0.8)
        print("   ✓ Added 4 memories")
        
        # Test 2: Semantic search
        print("\n2. Testing semantic search...")
        results = store.retrieve("What do I like to eat?", n_results=3)
        print(f"   Query: 'What do I like to eat?'")
        print(f"   Found {len(results)} results:")
        for r in results:
            print(f"     - [{r['type']}] {r['content'][:50]}... (distance: {r['distance']:.3f})")
        
        # Test 3: Type filtering
        print("\n3. Testing type filtering...")
        prefs = store.get_memories_by_type("preference")
        print(f"   Found {len(prefs)} preferences")
        
        # Test 4: Identity
        print("\n4. Testing identity storage...")
        store.set_identity("name", "Test User", 0.95)
        identity = store.get_identity()
        print(f"   Identity: {identity}")
        
        print("\n✅ All tests passed!")
        return True
        
    except ImportError as e:
        print(f"\n❌ Import error: {e}")
        print("\nPlease install dependencies:")
        print("  pip install sentence-transformers chromadb")
        return False
    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_memory_retriever():
    """Test the retriever with scoring."""
    print("\n" + "="*60)
    print("🧪 Testing EmbeddingMemoryRetriever...")
    
    try:
        from brain.embedding_memory_store import EmbeddingMemoryStore
        from brain.embedding_memory_retriever import EmbeddingMemoryRetriever
        
        store = EmbeddingMemoryStore()
        retriever = EmbeddingMemoryRetriever(store)
        
        # Add some test data
        store.add_memory("preference", "I love playing guitar", 0.9)
        store.add_memory("habit", "I exercise every morning", 0.85)
        
        # Test retrieval
        print("\n1. Testing relevant memory retrieval...")
        results = retriever.retrieve_relevant("What are my hobbies?", max_memories=3)
        print(f"   Query: 'What are my hobbies?'")
        print(f"   Found {len(results)} relevant memories")
        
        for r in results:
            print(f"     - [{r['type']}] {r['content'][:50]}...")
        
        print("\n✅ Retriever tests passed!")
        return True
        
    except Exception as e:
        print(f"\n❌ Retriever test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_consent_system():
    """Test privacy consent system."""
    print("\n" + "="*60)
    print("🧪 Testing MemoryConsent...")
    
    try:
        from brain.memory_consent import MemoryConsent
        
        consent = MemoryConsent()
        
        # Test levels
        print("\n1. Testing consent levels...")
        consent.set_level("limited")
        print(f"   Set level to: {consent.get_level()}")
        print(f"   Allowed types: {consent.get_allowed_types()}")
        
        # Test should_store
        print("\n2. Testing storage permissions...")
        print(f"   Should store 'preference': {consent.should_store('preference')}")
        print(f"   Should store 'identity': {consent.should_store('identity')}")
        
        print("\n✅ Consent system tests passed!")
        return True
        
    except Exception as e:
        print(f"\n❌ Consent test failed: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    print("="*60)
    print("Sentri Memory System Test Suite")
    print("="*60)
    
    results = []
    
    results.append(("EmbeddingMemoryStore", test_embedding_store()))
    results.append(("EmbeddingMemoryRetriever", test_memory_retriever()))
    results.append(("MemoryConsent", test_consent_system()))
    
    print("\n" + "="*60)
    print("Test Summary")
    print("="*60)
    
    for name, passed in results:
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"{status} - {name}")
    
    all_passed = all(r[1] for r in results)
    
    if all_passed:
        print("\n🎉 All tests passed! Your memory system is ready.")
        print("\nNext steps:")
        print("1. Run the migration: python brain/migrate_to_embeddings.py")
        print("2. Launch Sentri: python main.py")
    else:
        print("\n⚠️  Some tests failed. Please check the errors above.")
        sys.exit(1)
