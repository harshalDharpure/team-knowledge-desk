# ◆ Team Knowledge Desk

### The right knowledge for the right people.

Team Knowledge Desk is a hands-on exploration of a difficult enterprise search problem: **what happens when two people ask the same question but are allowed to see different documents?**

Choose a fictional identity, search a small synthetic knowledge base, and inspect the sources visible to that role. The search filters documents by tenant and role **before** calculating relevance scores.

![Python](https://img.shields.io/badge/Python-3.10%2B-4169c9?style=flat-square) ![Status](https://img.shields.io/badge/status-live%20prototype-f0a36b?style=flat-square) ![Data](https://img.shields.io/badge/data-synthetic-6876d4?style=flat-square)

**[Open the live synthetic demo](https://team-knowledge-desk.vercel.app/)**

> **Current stage:** retrieval foundation and optional model integration. It is **not yet a complete RAG product**: no model provider has been connected or verified, and there is no real authentication, persistent document store, vector search, or independent security audit. Public answer generation is disabled.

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

The current ranker uses lexical term frequency and inverse-document-frequency-style scoring. It computes ranking statistics **only over authorized documents**. It does not yet use embeddings, a vector database, or semantic reranking.

## 🚀 Run locally

You need Python 3.10 or newer. No third-party packages or paid services are required for retrieval.

```powershell
cd rag-projects/team-knowledge-desk
python app.py
```

Open [http://127.0.0.1:8010](http://127.0.0.1:8010). Press **Ctrl+C** to stop the server. If you cloned this repository directly, run the commands from its root and omit the `cd` line.

## 🧠 Connect a model later

The optional answer endpoint accepts an **HTTPS OpenAI-compatible chat-completions endpoint**, API key, and model name through environment variables. It returns an explicit unavailable message until they are configured. Example environment variable names are in [`.env.example`](.env.example); the application does not load that file automatically.

```powershell
$env:TKD_MODEL_ENDPOINT = 'https://YOUR-PROVIDER/v1/chat/completions'
$env:TKD_MODEL_NAME = 'YOUR-MODEL'
$env:TKD_MODEL_API_KEY = 'YOUR-KEY'
python app.py
```

Use a provider and model you have authorization to use; its pricing and free-tier terms depend on the provider. Set secrets privately, never commit them, and never paste real keys into a public issue or chat. When generation is enabled, the question and retrieved source text are sent to that provider. Use synthetic information only. The provider integration is tested with a mock but has **not** been verified against a real model here.

Source IDs mentioned by the model are listed, but the application does **not** verify that a citation supports a claim. Treat retrieved content as untrusted; prompt-injection protection and groundedness require further engineering and testing.

## 🧪 Tests and evidence

```powershell
python -m unittest -v
python evaluate.py
node --test ui.test.js
```

The Python tests require no third-party packages; the interface test additionally requires Node.js. The smoke evaluation contains five handcrafted synthetic questions. The most recent local run retrieved the expected document in the top three for **5/5** questions and passed two example role/tenant checks. This tiny, hand-built set is a development check, **not a general benchmark or a claim of production accuracy**. Tests also check that adding an inaccessible document does not change an authorized user's ranking and that stale results are cleared when switching identities. On 13 December 2026, the public page, employee/manager retrieval behavior, and disabled public generation endpoint were checked.

## 🛠️ What comes next

- Real identity and server-enforced access controls; no caller-selected roles.
- Durable document ingestion, versioning, deletion, and permission revocation.
- Hybrid keyword/vector retrieval, reranking, and a larger labeled evaluation set.
- Real model-provider validation, citation verification, and adversarial testing.
- Observability, quotas, deployment automation, and a reviewed public-demo design.

## 🤝 Feedback

If you try the project, an issue describing a retrieval failure, confusing explanation, or reproducible bug is genuinely useful. For a broader tour, see [Harshal's portfolio](https://enterprise-ai-portfolio.vercel.app/).
