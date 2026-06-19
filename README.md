# 🧠 RAG-Based AI Knowledge Assistant

> Upload PDFs → Ask questions → Get cited answers grounded in your documents.

---

## Architecture

```
PDF Upload → Text Extraction → Chunking → Embeddings → ChromaDB
                                                          ↕
User Question → Embed Query → Similarity Search → Top-k Chunks → GPT-4o → Answer + Citations
```

## Tech Stack

| Layer        | Technology                        |
|--------------|-----------------------------------|
| Backend API  | FastAPI + Uvicorn                 |
| RAG Chain    | LangChain (ConversationalRAG)     |
| Embeddings   | OpenAI `text-embedding-3-small`   |
| Vector Store | ChromaDB (local) / FAISS          |
| LLM          | GPT-4o-mini (swappable to Llama3) |
| PDF parsing  | PyMuPDF                           |
| Frontend     | Streamlit                         |

---

## Setup

### 1. Clone & install

```bash
git clone <your-repo>
cd rag-assistant
pip install -r requirements.txt
```

### 2. Configure environment

```bash
cp .env.example .env
# Edit .env and add your OPENAI_API_KEY
```

### 3. Run the backend

```bash
cd backend
uvicorn main:app --reload --port 8000
```

API docs available at: http://localhost:8000/docs

### 4. Run the frontend (separate terminal)

```bash
streamlit run frontend/app.py
```

App available at: http://localhost:8501

---

## Usage

1. Open the Streamlit app at `http://localhost:8501`
2. Upload a PDF via the sidebar
3. Ask questions in the chat — answers include page citations

### API example (cURL)

```bash
# Upload a PDF
curl -X POST http://localhost:8000/upload \
  -F "file=@my_document.pdf"

# Ask a question
curl -X POST http://localhost:8000/ask \
  -H "Content-Type: application/json" \
  -d '{"question": "What is the refund policy?", "session_id": "user-123"}'

# List all sources
curl http://localhost:8000/sources

# Clear session memory
curl -X DELETE http://localhost:8000/session/user-123
```

---

## Features

- ✅ PDF upload & automatic chunking
- ✅ Semantic search with vector embeddings
- ✅ Chat memory (last 6 turns)
- ✅ Source citations (filename + page number)
- ✅ Per-user session isolation
- ✅ Swap LLM (GPT-4o → Llama 3 via Ollama) with one env var

## Swap to a local model (Ollama / Llama 3)

```bash
# 1. Install Ollama: https://ollama.ai
# 2. Pull the model
ollama pull llama3

# 3. In rag_chain.py, replace ChatOpenAI with:
from langchain_community.llms import Ollama
self.llm = Ollama(model="llama3", base_url="http://localhost:11434")
```

---

## Resume bullet

> Built a RAG-based AI assistant that ingests PDF documents, performs semantic retrieval using vector embeddings (ChromaDB + OpenAI), and generates context-aware answers with source citations using GPT-4o via LangChain, reducing hallucinations and grounding responses in source documents.
