# Assignment 2

## 1. Self-rating

A = can code independently · B = can code under supervision · C = little or no understanding

| Area | Rating | Evidence |
| --- | --- | --- |
| LLM | A | [NyayaLens](https://github.com/Alok-28/NyayaLens): a hybrid-retrieval RAG system with citation validation, LLM output guardrails, caching and rate limiting. [RetellAI Voice Agent](https://github.com/Alok-28/RetellAI-Voice-Agent): an LLM voice agent wired to n8n workflows. |
| Deep Learning | A | [PhishGuard](https://github.com/Alok-28/PhishGuard): a character-level CNN in PyTorch with adversarial training. [WeedScan](https://github.com/Alok-28/WeedScan): a YOLO object detector trained on a custom dataset and served as ONNX. |
| AI (applied systems) | A | End-to-end products that put models behind FastAPI services and React or Next.js front ends: NyayaLens, PhishGuard, WeedScan, [KrishiSevaAI](https://github.com/Alok-28/KrishiSevaAI). |
| ML | A | PhishGuard: feature engineering on URLs, a Random Forest, ensembling, and evaluation on a 108,018-URL held-out set with precision, recall, FPR and ROC-AUC. |

---

## 2. Architecture of an LLM chatbot

An LLM chatbot is not just a model behind a text box. It is a pipeline with an orchestrator in the middle: it grounds the model in your data through retrieval, gives it memory and tools, and checks what goes in and out. The model is the most replaceable part; retrieval quality, guardrails and evaluation decide whether the bot can be trusted.

![LLM chatbot architecture](images/llm-chatbot-architecture.png)

Each message runs down the left column; the orchestrator calls memory, retrieval and tools, and retrieval reads from a vector index that the offline pipeline keeps up to date.

### Key components

| Component | Role | Typical choices |
| --- | --- | --- |
| Channel and UI | Where users talk to the bot; streams tokens back | Web widget, mobile app, WhatsApp, voice (STT + TTS) |
| API gateway | Authentication, sessions, rate limiting, request logging | FastAPI / Node behind a gateway, Redis for limits |
| Input guardrails | Block prompt injection, redact PII, moderate abuse, check scope | Rule filters + a small classifier or moderation API |
| Orchestrator | Routes the query (chit-chat, FAQ, RAG, tool), rewrites it, assembles the prompt, runs the agent loop | Custom code, LangGraph, LlamaIndex |
| Conversation memory | Recent turns, rolling summaries of older turns, long-term user facts | Redis / Postgres; summarise when near the context limit |
| Retriever (RAG) | Finds the passages the answer must be based on | Hybrid search: vector + BM25 keyword, then a cross-encoder reranker |
| Ingestion pipeline (offline) | Parses sources, chunks them, attaches metadata, embeds and indexes | Chunks of 300–800 tokens with overlap; re-index on change |
| Vector database | Stores embeddings and answers nearest-neighbour queries with metadata filters | pgvector, Qdrant, Pinecone, Weaviate (see section 3) |
| LLM | Generates the answer from instructions + retrieved context | Hosted API (Claude, GPT, Gemini) or self-hosted (Llama, Mistral via vLLM) |
| Tools / function calling | Lets the model act or fetch live data: APIs, SQL, calculators, bookings | JSON-schema tool definitions; the orchestrator executes them |
| Output guardrails | Check every claim is backed by a retrieved source, validate JSON, filter unsafe content, add citations | Citation matching, schema validation, fallback answers |
| Observability and evaluation | Trace each step, track cost and latency, score answers on a fixed test set, collect feedback | LangSmith / Langfuse / OpenTelemetry; RAGAS-style metrics |

### Request flow

1. The user's message arrives through the gateway, which authenticates it and applies rate limits.
2. Input guardrails screen it; the orchestrator loads memory and decides the route.
3. For a knowledge question, the query is rewritten into a standalone question and sent to hybrid retrieval; the top results are reranked to about 5 chunks.
4. The prompt is assembled: system instructions, retrieved chunks with source IDs, a summary of the conversation, tool definitions.
5. The LLM answers or calls a tool; the orchestrator runs the tool and feeds the result back until the model produces a final answer.
6. Output guardrails verify citations and format, then the answer streams to the user and the turn is logged for evaluation.

### How I would build it

1. **Scope and data:** define what the bot must answer and refuse; collect and clean the source documents.
2. **Evaluation set first:** write 50–200 real questions with expected answers, so every change is measured.
3. **Baseline:** a plain prompt + simple vector RAG; measure retrieval hit rate and answer faithfulness.
4. **Improve retrieval:** better chunking, metadata filters, hybrid search, reranking; this usually gives the largest gains.
5. **Add memory, tools and guardrails** as the use case demands, then load-test, add caching, and deploy with tracing and a feedback button.
6. **Fine-tune only if needed:** when prompting and RAG cannot fix tone or format, fine-tune a smaller model on logged conversations.

---

## 3. Vector databases

A vector database stores embeddings (lists of numbers that capture meaning) and finds the ones closest to a query embedding in milliseconds, even across millions of items. It is the memory behind semantic search, RAG chatbots, recommendations and duplicate detection.

### How it works

- **Embeddings:** an embedding model turns text, images or audio into a vector, typically 384–3072 dimensions. Similar meanings land close together, so "vehicle theft" sits near "stole a car" even with no shared words.
- **Similarity:** closeness is measured by cosine similarity, dot product or Euclidean (L2) distance.
- **Approximate nearest neighbour (ANN) indexes:** comparing the query with every vector is too slow at scale, so the database builds an index that trades a little recall for large speed-ups. HNSW (a layered graph walked from coarse to fine) is the common default; IVF clusters vectors and searches only the nearest clusters; product quantization compresses vectors to save memory.
- **Metadata filtering:** each vector carries a payload (source, date, tenant, category), so a query can ask for "closest chunks, but only from 2024 and only this client's documents".
- **Hybrid search:** dense vectors capture meaning but miss exact tokens like IDs or section numbers, so good systems combine them with keyword (BM25 or sparse vector) scores.
- **Operations:** inserts, updates and deletes without full rebuilds, replication, sharding, backups and access control: the reasons to use a database rather than a library like FAISS.

### Main options

| Option | Type | Strengths | Trade-offs |
| --- | --- | --- | --- |
| pgvector | Postgres extension | Vectors live next to relational data; SQL joins, transactions, one system to run | Tuning and scaling are on you; best below roughly tens of millions of vectors |
| Pinecone | Fully managed SaaS | No infrastructure, serverless scaling, fast to start | Closed source, vendor lock-in, cost grows with usage, limited control over data location |
| Qdrant | Open source (Rust), self-host or cloud | Filtering built into the HNSW search, native dense + sparse hybrid, quantization | One more service to operate if self-hosted |
| Weaviate | Open source, self-host or cloud | Built-in hybrid search and embedding modules, GraphQL API | Heavier to run; more moving parts |
| Milvus / Zilliz | Open source, distributed | Built for billions of vectors, GPU indexes | Complex cluster for small projects |
| Chroma | Open source, embedded | Simplest for prototypes and notebooks | Not aimed at large multi-tenant production |
| FAISS | Library, not a database | Very fast, many index types | No persistence, filtering or CRUD out of the box |

### My choice for a defined problem

**Problem:** a legal research assistant for Indian law firms. It must search about 50,000 court judgments plus the BNS, BNSS and BSA statutes, roughly 2 million chunks. Lawyers ask questions like "bail granted for BNS 318(4) cheating, Delhi High Court, after 2024". Requirements:

1. Strict metadata filters on court, year, act and section in every query.
2. Exact matching of section numbers ("318(4)") alongside semantic matching.
3. Isolation between law firms (multi-tenancy).
4. Client data kept in India.
5. Predictable cost as the corpus grows.

**Choice: Qdrant, self-hosted in an Indian cloud region.**

| Requirement | Why Qdrant fits |
| --- | --- |
| Heavy filtering | Applies payload filters during the HNSW graph search, so a narrow filter does not empty the top-k result |
| Exact section numbers | Stores dense and sparse (keyword) vectors together and fuses their scores in one query |
| Multi-tenancy | Payload-based tenant partitioning or a collection per firm |
| Data in India | Open source, so it runs on infrastructure in an Indian region |
| Cost at 2M+ vectors | Scalar or binary quantization cuts memory several-fold; no per-query fees |

**Runner-up: pgvector.** If the firm's case metadata already lives in Postgres and the corpus stays near a few million chunks, pgvector keeps everything in one database with SQL joins. I would move to Qdrant once filtered-search latency or index size became a problem.

**What I learned in NyayaLens:** I used Pinecone there because it was fastest to set up with hosted embeddings. Dense search alone was not enough for a domain full of section numbers, so the retriever merges Pinecone's top results with keyword matches and always includes sections the user names. Getting hybrid search natively is why it ranks high in this choice.
