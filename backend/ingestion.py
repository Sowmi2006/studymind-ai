"""
ingestion.py — Load PDFs, chunk text, embed, and store in ChromaDB.
Usage: python ingestion.py --file path/to/document.pdf
"""

import os
import argparse
import hashlib
from pathlib import Path
from dotenv import load_dotenv

import fitz  # PyMuPDF
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_chroma import Chroma

load_dotenv()

CHROMA_DB_PATH = os.getenv("CHROMA_DB_PATH", "./data/chroma_db")
CHUNK_SIZE     = int(os.getenv("CHUNK_SIZE", 800))
CHUNK_OVERLAP  = int(os.getenv("CHUNK_OVERLAP", 100))


def extract_text_from_pdf(pdf_path: str) -> list[dict]:
    """Extract text page-by-page from a PDF, returning [{page, text}]."""
    doc = fitz.open(pdf_path)
    pages = []
    for page_num, page in enumerate(doc, start=1):
        text = page.get_text("text").strip()
        if text:
            pages.append({"page": page_num, "text": text})
    doc.close()
    return pages


def chunk_pages(pages: list[dict], source: str) -> list[dict]:
    """Split page texts into overlapping chunks with metadata."""
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        separators=["\n\n", "\n", ". ", " ", ""],
    )
    chunks = []
    for page in pages:
        splits = splitter.split_text(page["text"])
        for i, split in enumerate(splits):
            chunk_id = hashlib.md5(
                f"{source}-p{page['page']}-c{i}".encode()
            ).hexdigest()[:12]
            chunks.append({
                "id":       chunk_id,
                "text":     split,
                "metadata": {
                    "source":     source,
                    "page":       page["page"],
                    "chunk_index": i,
                },
            })
    return chunks


def ingest_pdf(pdf_path: str) -> int:
    """Full pipeline: PDF → chunks → embeddings → ChromaDB. Returns chunk count."""
    path     = Path(pdf_path)
    source   = path.name

    print(f"📄 Extracting text from: {source}")
    pages  = extract_text_from_pdf(pdf_path)
    chunks = chunk_pages(pages, source)
    print(f"✂️  Created {len(chunks)} chunks from {len(pages)} pages")

    embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
    vectordb   = Chroma(
        persist_directory=CHROMA_DB_PATH,
        embedding_function=embeddings,
        collection_name="knowledge_base",
    )

    texts     = [c["text"]     for c in chunks]
    metadatas = [c["metadata"] for c in chunks]
    ids       = [c["id"]       for c in chunks]

    print(f"🧠 Embedding and storing in ChromaDB…")
    vectordb.add_texts(texts=texts, metadatas=metadatas, ids=ids)

    print(f"✅ Ingested {len(chunks)} chunks → {CHROMA_DB_PATH}")
    return len(chunks)


def list_sources() -> list[str]:
    """Return all unique document sources currently in the vector store."""
    embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
    vectordb   = Chroma(
        persist_directory=CHROMA_DB_PATH,
        embedding_function=embeddings,
        collection_name="knowledge_base",
    )
    results = vectordb.get(include=["metadatas"])
    sources = sorted({m["source"] for m in results["metadatas"]})
    return sources


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Ingest a PDF into ChromaDB")
    parser.add_argument("--file", required=True, help="Path to PDF file")
    args = parser.parse_args()
    ingest_pdf(args.file)
