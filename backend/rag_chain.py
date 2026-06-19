"""
rag_chain.py — Retrieval-Augmented Generation chain with chat memory and citations.
"""

import os
import time
from dotenv import load_dotenv

from langchain_groq import ChatGroq
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_chroma import Chroma
from langchain.memory import ConversationBufferWindowMemory
from langchain.chains import ConversationalRetrievalChain
from langchain.prompts import PromptTemplate

load_dotenv()

CHROMA_DB_PATH = os.getenv("CHROMA_DB_PATH", "./data/chroma_db")
RETRIEVAL_K    = int(os.getenv("RETRIEVAL_K", 5))
SESSION_TTL    = 60 * 60  # 1 hour

QA_PROMPT = PromptTemplate(
    input_variables=["context", "question", "chat_history"],
    template="""You are an expert AI Knowledge Assistant. Answer the user's question
using ONLY the provided context from the knowledge base.

Rules:
- Be concise and accurate.
- Always cite your sources in the format: [Source: filename.pdf, Page X]
- If the context does not contain enough information, say:
  "I couldn't find a clear answer in the uploaded documents."
- Do NOT make up facts outside the context.

Chat history:
{chat_history}

Context from documents:
{context}

Question: {question}

Answer (with citations):""",
)


class RAGChain:
    def __init__(self, session_id: str = "default"):
        self.session_id  = session_id
        self.last_active = time.time()

        self.embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
        self.vectordb   = Chroma(
            persist_directory=CHROMA_DB_PATH,
            embedding_function=self.embeddings,
            collection_name="knowledge_base",
        )
        self.retriever = self.vectordb.as_retriever(
            search_type="similarity",
            search_kwargs={"k": RETRIEVAL_K},
        )
        self.llm = ChatGroq(
            model="llama-3.3-70b-versatile",
            temperature=0.1,
        )
        self.memory = ConversationBufferWindowMemory(
            k=6,
            memory_key="chat_history",
            return_messages=True,
            output_key="answer",
        )
        self.chain = ConversationalRetrievalChain.from_llm(
            llm=self.llm,
            retriever=self.retriever,
            memory=self.memory,
            return_source_documents=True,
            combine_docs_chain_kwargs={"prompt": QA_PROMPT},
            verbose=False,
        )

    def ask(self, question: str) -> dict:
        self.last_active = time.time()
        result = self.chain.invoke({"question": question})

        seen, sources = set(), []
        for doc in result.get("source_documents", []):
            meta = doc.metadata
            key  = (meta.get("source", "unknown"), meta.get("page", "?"))
            if key not in seen:
                seen.add(key)
                sources.append({
                    "source":  meta.get("source", "unknown"),
                    "page":    meta.get("page", "?"),
                    "excerpt": doc.page_content[:200] + "…",
                })

        return {"answer": result["answer"], "sources": sources}

    def clear_memory(self):
        self.memory.clear()


_sessions: dict[str, RAGChain] = {}


def _cleanup_expired():
    now = time.time()
    expired = [sid for sid, chain in _sessions.items()
               if now - chain.last_active > SESSION_TTL]
    for sid in expired:
        del _sessions[sid]


def get_chain(session_id: str = "default", **kwargs) -> RAGChain:
    """**kwargs added to absorb any unexpected keyword arguments."""
    _cleanup_expired()
    if session_id not in _sessions:
        _sessions[session_id] = RAGChain(session_id)
    return _sessions[session_id]


def clear_session(session_id: str):
    if session_id in _sessions:
        _sessions[session_id].clear_memory()
        del _sessions[session_id]