# 🤖 Invoice Circle Documentation Chatbot

A lightweight **RAG (Retrieval-Augmented Generation)** chatbot that answers user questions using Invoice Circle's documentation — without sending entire pages to the LLM.

---

## 💡 How It Works

Instead of dumping all documentation into the prompt, the system uses a **3-stage retrieval pipeline** to find only the most relevant content before calling the model.

```
User Question
     │
     ▼
┌──────────────────────────────┐
│  Stage 1 · Metadata Search   │  ← search only titles, headings & keywords
│  Finds top 2 relevant files  │    (no full file content loaded yet)
└──────────────┬───────────────┘
               │
               ▼
┌──────────────────────────────┐
│  Stage 2 · Section Retrieval │  ← loads only the matched files
│  Splits into sections        │    splits by ## / ### headings
│  BM25 ranks top 3 sections   │    picks the 3 most relevant sections
└──────────────┬───────────────┘
               │
               ▼
┌──────────────────────────────┐
│  Stage 3 · Response          │  ← sends only those 3 sections as context
│  Prompt built from sections  │    not the whole documentation page
│  Ollama generates answer     │
└──────────────┬───────────────┘
               │
               ▼
          Final Answer
```

---

## 🗂️ Project Structure

```
project/
│
├── docs/                    # MDX documentation files
│   ├── intro.mdx
│   ├── cinvoices.mdx
│   ├── dpayments.mdx
│   ├── ecustomer.mdx
│   └── ...
│
├── data/
│   └── metadata.json        # Lightweight index (titles, keywords, headings)
│
├── mdx_to_json.py           # Generates metadata.json from MDX files
├── search.py                # Stage 1 — metadata search
├── section_retriever.py     # Stage 2 — section extraction + BM25 ranking
├── prompt_builder.py        # Stage 3 — builds prompt from top sections
├── ollama_client.py         # Handles Ollama API calls
├── chatbot.py               # Ties all stages together
└── main.py                  # Entry point
```

---

## 📋 Metadata System

Each MDX documentation file contains a hidden comment at the top that acts as a **search index**:

```mdx
{/*
SEARCH_DESCRIPTION:
invoice management sales invoice billing customer invoices
*/}

# Invoice Management
...
```

This comment is extracted into `metadata.json` at startup:

```json
[
  {
    "filename": "cinvoices.mdx",
    "title": "Invoice Management",
    "description": "invoice management sales invoice billing customer invoices",
    "headings": ["Create Invoice", "Invoice Number", "Bill To", "Due Date"]
  }
]
```

> ✅ The comment is invisible on the Docusaurus site — it only serves the chatbot.

---

## 🔍 Stage 1 — Metadata Search

BM25 search runs against the lightweight metadata only. Fields are weighted by importance:

| Field       | Weight | Reason                              |
|-------------|--------|-------------------------------------|
| Title       | × 5    | Most specific signal                |
| Headings    | × 3    | Section-level relevance             |
| Description | × 2    | Keyword-rich, manually curated      |
| Filename    | × 1    | Weak signal, last resort            |

**Output:** Top 2 matching filenames — full file content is not loaded yet.

---

## ✂️ Stage 2 — Section Retrieval

Only the top 2 matched files are loaded. Each file is split into sections using `##` and `###` headings:

```
## Create Invoice          ← parent section
   ### Invoice Number      ← child section
   ### Due Date            ← child section

## Payment Settings        ← parent section
   ### Payment Methods     ← child section
```

Each section becomes a searchable unit:

```json
{
  "section_title": "Invoice Number",
  "parent_section": "Create Invoice",
  "content": "The invoice number is auto-generated..."
}
```

BM25 ranks all sections across both files. **Top 3 sections are selected.**

---

## 📝 Stage 3 — Prompt Construction

Only the top 3 sections are sent to Ollama — not the full page:

```
Section: Add Payment
Content: To record a payment, click the Add Payment button...

Section: Required Fields
Content: Customer name, amount, payment mode, and date are required...

Section: Typical Fields in Payment Form
Content: Additional fields include reference number and notes...
```

### Prompt Template

```python
prompt = f"""/no_think
<|system|>
You are Invoice Circle Documentation Assistant.
Answer ONLY from the documentation provided.
If the answer is not in the documentation, say: "This information is not in the documentation."
Be concise. 3-5 sentences maximum. No reasoning. No extra explanation.
<|end|>

<|context|>
{context}
<|end|>

<|user|>
{question}
<|end|>

<|assistant|>"""
```

> `/no_think` disables Qwen3's reasoning mode for faster responses.

---

## 📦 Technologies

| Technology | Purpose |
|---|---|
| Python | Core language |
| rank_bm25 | BM25 keyword search |
| scikit-learn | TF-IDF scoring |
| Ollama | Local LLM inference |
| Docusaurus | Documentation site (shared MDX source) |
| Regular Expressions | MDX parsing & section splitting |
| JSON | Lightweight metadata index |

---

## ⚡ Why This Approach

| Problem | Solution |
|---|---|
| Sending full docs to LLM is slow | Only 3 sections sent per query |
| Large context = higher hallucination | Focused context = more accurate answers |
| Loading all files is wasteful | Only 2 files loaded per query |
| Hard to scale with more docs | Adding a doc = add file + add comment + regenerate metadata |

---

## 🔄 Example Query Flow

```
User:
"How do I add a payment?"

Stage 1 — Metadata Search:
  → dpayments.mdx   (score: 0.91)
  → cinvoices.mdx   (score: 0.74)

Stage 2 — Section Retrieval:
  → Add Payment
  → Required Fields
  → Typical Fields in Payment Form

Stage 3 — Ollama Response:
  "To add a payment, click the Add Payment button and fill in
   the required fields: customer, amount, payment mode, and date.
   Optional fields include reference number and notes."
```

---

## 🚀 Getting Started

### 1. Install dependencies

```bash
pip install rank-bm25 scikit-learn requests
```

### 2. Add search descriptions to your MDX files

```mdx
{/*
SEARCH_DESCRIPTION:
your keywords describing this page here
*/}
```

### 3. Generate metadata

```bash
python mdx_to_json.py
```

### 4. Run the chatbot

```bash
python main.py
```

> Make sure Ollama is running and your model is pulled before starting.

---

## 🔮 Future Improvements

- [ ] Query expansion & synonym matching
- [ ] Stemming / lemmatization
- [ ] Hybrid BM25 + embeddings reranking
- [ ] Streaming responses
- [ ] Multi-turn conversation memory
- [ ] Automatic metadata generation from MDX content
- [ ] Section-level caching