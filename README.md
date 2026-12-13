# ◆ Team Knowledge Desk

### The right knowledge for the right people.

Team Knowledge Desk is a hands-on exploration of a difficult enterprise search problem: **what happens when two people ask the same question but are allowed to see different documents?**

Choose a fictional identity, search a small synthetic knowledge base, and inspect the sources visible to that role. The search filters documents by tenant and role **before** calculating relevance scores.

![Python](https://img.shields.io/badge/Python-3.10%2B-4169c9?style=flat-square) ![Status](https://img.shields.io/badge/status-live%20prototype-f0a36b?style=flat-square) ![Data](https://img.shields.io/badge/data-synthetic-6876d4?style=flat-square)

**[Open the live synthetic demo](https://team-knowledge-desk.vercel.app/)**

> **Current stage:** retrieval foundation and free-model integration. It is **not yet a complete production RAG product**: no real model response has yet been verified, and there is no real authentication, persistent document store, vector search, independent security audit, or durable public usage quota.

## ✨ Try the idea

1. Select **North · Employee** and search for `training budget`.
2. Switch to **North · Manager** and run the same search.
3. Compare the visible sources. The fictional budget document is available to the manager, not the employee.
4. Try **South · Employee** to see a separate fictional tenant.

The roles are a demonstration: anyone using the interface can switch them. They are **not** real user identities or access controls suitable for sensitive data. Do not enter real company information. The public demo contains only fictional documents; the development server itself binds to localhost.

## 🧭 How it works

```mermaid
flowchart LR
    A[Question + simulated identity] --> B[Filter by tenant and role]
    B --> C[Rank authorized documents]
    C --> D[Show source references]
    D --> E{Model configured?}
    E -->|Yes| F[Optional generated answer]
    E -->|No| G[Retrieval remains available]
```

The ranker combines BM25-style keyword search with character-trigram typo tolerance using reciprocal rank fusion. Both channels and their ranking statistics operate **only over authorized documents**. This is hybrid lexical retrieval, not semantic search; it does not yet use embeddings, a vector database, or semantic reranking.

## 🚀 Run locally

You need Python 3.10 or newer. No third-party packages or paid services are required for retrieval.

```powershell
cd rag-projects/team-knowledge-desk
python app.py
```

Open [http://127.0.0.1:8010](http://127.0.0.1:8010). Press **Ctrl+C** to stop the server. If you cloned this repository directly, run the commands from its root and omit the `cd` line.

## 🧠 Connect a free model

The optional answer endpoint uses [OpenRouter's free router](https://openrouter.ai/openrouter/free). The endpoint and `openrouter/free` model are fixed in code, with no paid-model fallback. It returns an explicit unavailable message until `TKD_MODEL_API_KEY` is configured. The application does not automatically load [`.env.example`](.env.example).

```powershell
$env:TKD_MODEL_API_KEY = 'YOUR-OPENROUTER-KEY'
python app.py
```

Set the key privately in your shell or Vercel environment variables; never commit it or paste it into a public issue or chat. When generation is enabled, the question and retrieved source text are sent to OpenRouter. Use synthetic information only. Its free router has limited availability and rate limits, and the model selected can change. The integration is tested with a mock but has **not** yet been verified against a real model here.

The public endpoint permits only three predefined questions—`training budget`, `remote work`, and `security incident`—to avoid sending arbitrary user content to the provider. It checks that citation IDs refer to retrieved documents and rejects unknown or missing citations. This does **not** verify that a citation supports a claim. Treat retrieved content as untrusted; prompt-injection protection and groundedness require further engineering and testing. Free-provider limits are shared across visitors and can be exhausted; there is no application-level durable quota.

## 🧪 Tests and evidence

```powershell
python -m unittest -v
python evaluate.py
node --test ui.test.js
```

The Python tests require no third-party packages; the interface test additionally requires Node.js. The smoke evaluation contains six handcrafted synthetic questions, including a typo. Run `python evaluate.py` to see recall@3, MRR@3, individual results, and two example role/tenant checks. This tiny, hand-built set is a development check, **not a general benchmark or a claim of production accuracy**. Tests also check that adding an inaccessible document does not change an authorized user's ranking and that stale results are cleared when switching identities. On 13 December 2026, the public page and employee/manager retrieval behavior were checked; generation is unverified until a provider key is available.

## 🛠️ What comes next

- Real identity and server-enforced access controls; no caller-selected roles.
- Durable document ingestion, versioning, deletion, and permission revocation.
- Hybrid keyword/vector retrieval, reranking, and a larger labeled evaluation set.
- Real model-provider validation, citation verification, and adversarial testing.
- Observability, quotas, deployment automation, and a reviewed public-demo design.

## 🤝 Feedback

If you try the project, an issue describing a retrieval failure, confusing explanation, or reproducible bug is genuinely useful. For a broader tour, see [Harshal's portfolio](https://enterprise-ai-portfolio.vercel.app/).

## 🧩 The five-project collection

- [Team Knowledge Desk](https://github.com/harshalDharpure/team-knowledge-desk) · [Live demo](https://team-knowledge-desk.vercel.app/)
- [Financial Report Explorer](https://github.com/harshalDharpure/financial-report-explorer) · [Live demo](https://financial-report-explorer.vercel.app/)
- [Incident Investigation Hub](https://github.com/harshalDharpure/incident-investigation-hub) · [Live demo](https://incident-investigation-hub.vercel.app/)
- [Policy & Contract Tracker](https://github.com/harshalDharpure/policy-contract-tracker) · [Live demo](https://policy-contract-tracker.vercel.app/)
- [Retrieval Quality Workbench](https://github.com/harshalDharpure/retrieval-quality-workbench) · [Live demo](https://retrieval-quality-workbench.vercel.app/)
