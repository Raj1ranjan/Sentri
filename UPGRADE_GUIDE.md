# Upgrade Guide: Embedding-Based Memory System

This guide will help you upgrade from keyword-based to embedding-based memory retrieval.

## What's New

✨ **Semantic Search** - Understands meaning, not just keywords
🔒 **Privacy Controls** - User consent system for memory storage
📊 **Memory Viewer** - See and manage what's stored
🎯 **Better Retrieval** - Finds relevant memories even with different wording

## Installation Steps

### 1. Install Dependencies

```bash
pip install sentence-transformers chromadb cryptography
```

Or use the updated requirements file:

```bash
pip install -r requirements.txt
```

### 2. Migrate Existing Memories

Run the migration script to convert your existing memories:

```bash
cd brain
python migrate_to_embeddings.py
```

This will:
- Convert all existing memories to embeddings
- Preserve identity, preferences, and facts
- Backup old memory.json to memory.json.backup

### 3. Test the System

Launch Sentri and try these queries:

```
"What do you remember about me?"
"What are my preferences?"
"Tell me something I told you before"
```

The system should now understand semantic similarity. For example:
- "What's my name?" and "Who am I?" will return the same results
- "What do I like?" will find preferences even if you said "I enjoy..."

## Privacy Settings

On first launch, you'll see a consent dialog with three options:

1. **Remember Everything** (Recommended)
   - Stores: identity, preferences, relationships, skills, goals, habits, facts, tasks
   
2. **Limited Memory**
   - Stores: preferences, tasks, goals only
   
3. **Session Only**
   - Nothing persists between sessions

You can change this anytime in the Settings tab.

## Memory Viewer

Access the Memory Viewer tab in the control center to:
- View all stored memories
- Filter by type
- Delete specific memories
- See confidence scores and timestamps

## Performance Notes

**First Run:**
- Downloads ~90MB sentence-transformer model (one-time)
- Takes 5-10 seconds to initialize

**After Setup:**
- Memory retrieval: ~50-100ms
- No internet required (runs locally)

## Comparison: Old vs New

### Old System (Keyword Matching)
```
Query: "What do I like?"
Matches: Only memories containing "like"
```

### New System (Semantic Search)
```
Query: "What do I like?"
Matches: 
- "I enjoy hiking"
- "My favorite food is pizza"
- "I prefer dark mode"
```

## Troubleshooting

### "Module not found" error
```bash
pip install sentence-transformers chromadb
```

### Migration fails
- Check that brain/memory.json exists
- Ensure you have write permissions
- Try running with `python -v migrate_to_embeddings.py` for verbose output

### Slow performance
- First run downloads the model (one-time)
- Subsequent runs should be fast
- If still slow, check disk space (ChromaDB needs ~100MB)

## Rollback

If you need to revert to the old system:

1. Restore backup:
```bash
cd brain
mv memory.json.backup memory.json
```

2. Uninstall new dependencies:
```bash
pip uninstall sentence-transformers chromadb
```

3. The system will automatically fall back to keyword-based retrieval

## Next Steps

Consider implementing:
- [ ] Memory decay (automatic forgetting)
- [ ] Memory consolidation (merge similar memories)
- [ ] Export/import memories
- [ ] Encrypted storage for sensitive data

See the main README for the full roadmap.
