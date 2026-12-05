# Docket — architecture and decisions

Open-source document Q&A: point it at a folder or a drive, ask questions, get answers with citations that the code has verified — and an eval suite in CI that fails when answers get worse.

Status: living document · last reviewed 2026-10-25 · next review 2027-01.

## The pipeline in one line

file → text **with structure** → chunks **with context** → vectors **and keywords** → Postgres (pgvector + full-text) → hybrid search → **rerank** → model answers **with verified citations** → **evals** say whether it got better.

## The seven steps

| # | Step | What Docket does | Why this way | Week |
|---|---|---|---|---|
| 1 | **Ingest** | `pypdf` + `python-docx` + Markdown. Every chunk keeps `file, page, section, char span`. `sha256` of the content makes re-uploads a no-op. Status `queued → parsing → ready → failed`; background task first, a queue when the design calls for it. Upgrade path: a layout-aware parser (Docling) when tables matter. | Retrieval quality is capped by parsing quality, and citations need page + span captured here, not reconstructed later. | W2 |
| 2 | **Chunk** | Split at headings and paragraphs; tables stay whole with the header row repeated; ~300 tokens (counted with `tiktoken`) with 50 overlap. Contextual retrieval (one generated line of context per chunk) is added only if the evals show a gain. | Fixed-size windows cut through sentences and tables; the chunk is the unit of retrieval **and** of citation. Chunking studies show tens of points of recall between strategies on the same corpus — so it is measured, not guessed. | W2 · W6 |
| 3 | **Embed** | Batches of 100–500 chunks per request. One `Embedder` interface; provider chosen in `.env` (OpenAI / Azure OpenAI, Gemini, Voyage, any OpenAI-compatible server such as Ollama or vLLM). **Fixed 1024 dimensions** (Matryoshka or native) so providers are interchangeable. Model name and version stored with every vector. | Embedding is paid once per document, querying on every question — batching decides the bill. Mixing two models in one table is silent corruption; the stored model name makes a switch an explicit migration. | W3 |
| 4 | **Store** | Postgres + pgvector (docker compose). `chunks(embedding vector(1024), tsv tsvector, page, section, source_id, tenant_id, model)`; HNSW cosine index, GIN index on `tsv`. | One database = one transaction, one backup, one permission model; the vector sits next to the row it describes. A dedicated vector database is a decision for tens of millions of vectors, not for v0.1 — see D1. | W3 |
| 5 | **Retrieve** | W4: `ORDER BY embedding <=> :q LIMIT 20`, filters (tenant, source, permissions) in the `WHERE`. W6: + full-text, Reciprocal Rank Fusion in SQL → top 30 → cross-encoder reranker (local `bge-reranker-v2-m3` or Cohere / Voyage behind one interface) → top 6 by token budget. Cut-offs come from the evals. | Dense search misses exact tokens (names, article numbers); lexical search misses paraphrases; both plus a reranker is the largest single quality gain in a RAG system. Hand-tuned similarity thresholds do not survive a model swap. | W4 · W6 |
| 6 | **Answer** | `POST /ask` streams over SSE. One `LLM` interface (Anthropic, OpenAI / Azure, Gemini). Structured output `{answer, citations: [{chunk_id, quote}]}`; the code checks that every quote is a substring of its chunk before it is shown; the model abstains when evidence is weak. `max_tokens` sized for the answer. No intent classifier in front of retrieval — the model gets `search` as a tool and decides when to call it. | A citation label the model wrote is a claim; a quote the code verified is evidence. A classifier call on every message is hidden latency and cost, and it guesses what the user meant. | W4 · W7 |
| 7 | **Evaluate** | `evals/golden.jsonl`: 20 questions with expected chunks and answers, growing to 50+. `pytest` computes precision@5, recall@5 and faithfulness (LLM-as-judge with a stronger model). CI fails on regression. The numbers live in the README. | Without numbers every improvement is an opinion. Every swap — chunker, embedding model, reranker, prompt — goes through the same set. | W5 |

Model calls per question: two (embed the question, write the answer) plus the reranker from W6.

## Decisions

- **D1 · Postgres + pgvector, not a vector database.** Revisit when vectors pass ~10M, when per-tenant isolation at that scale is required, or when p95 latency misses the 2-second budget with a tuned HNSW index.
- **D2 · 1024 dimensions, fixed.** `text-embedding-3-large`, `gemini-embedding-001`, `voyage-3-large`, Qwen3-Embedding and `bge-m3` all produce 1024 — one schema, provider switched by one variable.
- **D3 · Hybrid search + reranker from W6, proven by evals, not assumed.** The W5 eval numbers are the baseline; W6 must beat them or it does not merge.
- **D4 · Citations are structured output verified in code**, never labels in prose.
- **D5 · No intent classifier.** Tool use replaces it; a cheap model may route *inside* the provider layer, but every request reaches the same code path.
- **D6 · Evals are a CI gate**, not a notebook.
- **D7 · Provider layer, environment-switched**, for embeddings, chat and reranking alike. No provider name outside that module.
- **D8 · Retrieved text is data, not instructions.** Instructions live only in the system prompt; a poisoned-document corpus is part of the test suite (W9).

## Open questions

- Default embedding provider for a fresh clone: the cheapest option that does 1024 dimensions and is multilingual.
- SharePoint connector (W8): scope says Google Drive first; SharePoint may be dropped from v0.1.
- Contextual retrieval (W6): only if the eval gain pays for the ingestion cost.

## Roadmap

W1 kickoff (CI, `/health`) · W2 ingest + chunk · W3 embed + pgvector · W4 `/search`, `/ask` with citations, streaming · W5 eval suite as CI gate · W6 hybrid search + reranking · W7 MCP server (`search`, `ask`, `list_sources`) · W8 Google Drive connector · W9 security (poisoned corpus, PII option, per-source permissions, audit log) · W10 cost per question, caching, routing · W11 React chat, `docker compose up`, demo · W12 v0.1 release.

## Review schedule

Every quarter: embedding and reranker leaderboards (MTEB retrieval task, NDCG@10), pgvector release notes, context windows and prices of the major providers, citation and grounding features, one new chunking or retrieval study — and Docket's own eval numbers after every model swap.

## References

- Anthropic — *Introducing Contextual Retrieval* (2024): https://www.anthropic.com/news/contextual-retrieval
- Jina AI — *Late Chunking in Long-Context Embedding Models* (2024): https://jina.ai/news/late-chunking-in-long-context-embedding-models/
- pgvector: https://github.com/pgvector/pgvector
- Qwen3 Embedding and Reranking (2025): https://arxiv.org/abs/2506.05176
- MTEB leaderboard: https://huggingface.co/spaces/mteb/leaderboard
- RAGAS: https://docs.ragas.io/ · Docling: https://github.com/docling-project/docling
