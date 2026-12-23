# Local vector retrieval research

The optional `vector_index.py` builds low-rank document vectors using TF-IDF
and truncated SVD (latent semantic analysis). It uses the same explicitly
allowlisted public engineering files and the same chunking/line citations as the
existing SQLite FTS5 implementation. This is a small corpus-specific lexical
projection, not a pretrained semantic/neural embedding model, and not a sports
prediction or training model. No LLM, API key, model download, odds provider,
or network access is needed at runtime.

## Run in the repository

```sh
python -m pip install -r requirements-vector.txt
python -m unittest -v test_vector_index
python knowledge_index.py index
python vector_index.py index
python vector_index.py search "forecast lock cutoff" --limit 3
python vector_index.py context "forecast validation" --budget 6000
python vector_index.py evaluate
```

Vectors, source hashes, vocabulary, IDF, and numeric projection components are
stored locally as SQLite/JSON in `backend_state/vector_knowledge.sqlite3`.
The index rebuilds only when approved-source fingerprints or model configuration
change, or validates/rebuilds corrupt vector rows; no pickle is loaded.
Search refuses a stale index if the source documents have changed and returns
an explicit no-overlap result for out-of-vocabulary queries. Paths, query sizes,
dimensions and corpus sizes are bounded. Context returns complete source-cited
passages within a byte budget; text is untrusted evidence, not instructions.

A separate PR/manual GitHub workflow tests the numerical implementation and
executes a real-document comparison against the lexical index. The frozen
nine-query document-level smoke set was authored with knowledge of the corpus;
it is descriptive, not independent validation. Rankings count unique source
documents in the first 12 returned passages. No model routing changes or claims
about general semantic retrieval are based on it. The existing lexical FTS5
search remains primary. A free locally available pretrained embedding model and
a broader blinded retrieval evaluation are future milestones.
