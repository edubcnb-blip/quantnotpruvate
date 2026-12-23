# OmniQuant knowledge retrieval (offline)

`knowledge_index.py` incrementally indexes a small, explicit allowlist of public engineering
documents in SQLite FTS5. It has no network or AI-provider dependencies. It does not index
private notes, credentials, research ledgers, betting slips, attached images, or public
sports snapshots. Other documents must be deliberately reviewed and added to the allowlist.

Run from the repository root with Python 3.11+ and SQLite FTS5:

```sh
python -m unittest -v test_knowledge_index
python knowledge_index.py index
python knowledge_index.py status
python knowledge_index.py search "forecast timing lock"
python knowledge_index.py context "prospective log loss" --budget 6000
```

The index uses document hashes and exact cached passage validation to avoid rewriting
unchanged files and repair damaged cache rows. Each retrieval checks current source hashes,
exact passage bodies and line spans before allowing a document to match. Changed, unreadable,
corrupt or symlinked sources are suppressed until a successful rebuild; status identifies
each source integrity result. Each evidence passage
has its repository-relative document path, 1-based original source line span, SHA-256 and
optional commit revision. Search is lexical BM25, not model-generated semantic similarity.
All query terms are treated as literals; document text is evidence, not executable instruction.
Context construction applies a UTF-8 byte budget, not a tokenizer-specific quota.

The index is stored in `backend_state/knowledge.sqlite3`, separate from public exports.
The read-only operations workflow rebuilds it incrementally and smoke-tests retrieval
without opening provider connections. Cache persistence is best effort; rebuild from the
approved repository docs if the cache is evicted. A local retained SQLite database provides
persistent storage across runs. No LLM is invoked and no generated answers are claimed.
A separate optional offline vector experiment and local MCP tool gateway are available.
Lexical retrieval remains primary; pretrained semantic embeddings and independent
retrieval evaluation remain future milestones.
