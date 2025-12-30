from pathlib import Path
import faiss
import numpy as np
from sentence_transformers import SentenceTransformer

from ingestion.pdf_loader import extract_text_from_pdf
from ingestion.cleaner import clean_text
from ingestion.chunker import chunk_text
from db.db import get_user_db_connection

# ---------- PATHS ----------
PROJECT_ROOT = Path(__file__).resolve().parents[0]

FAISS_BASE_DIR = PROJECT_ROOT/ "faiss_data"
FAISS_BASE_DIR.mkdir(exist_ok=True)

model = SentenceTransformer(
    "all-MiniLM-L6-v2",
    device="cpu"
    )

def build_index_for_pdf(pdf_path: Path, user_context: dict):
    """
    Build / update FAISS + SQL index for a single PDF
    """

    if not pdf_path.exists():
        raise FileNotFoundError(f"PDF not found: {pdf_path}")

    # ---------- INSERT DOCUMENT ----------
    conn = get_user_db_connection(user_context)
    cursor = conn.cursor()
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS documents (
            id INT AUTO_INCREMENT PRIMARY KEY,
            filename VARCHAR(255),
            uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    cursor.execute(
        "INSERT INTO documents (filename) VALUES (%s)",
        (pdf_path.name,)
    )
    document_id = cursor.lastrowid
    conn.commit()
    
    table_name = f"pdf_{document_id}_chunks"
    cursor.execute(f"""
        CREATE TABLE {table_name} (
            id INT AUTO_INCREMENT PRIMARY KEY,
            page_num INT NOT NULL,
            text LONGTEXT NOT NULL
        )
    """)
    conn.commit()

    cursor.close()
    conn.close()
    print(f"Indexed document ID: {document_id}")

    # ---------- LOAD & CHUNK PDF ----------
    pages = extract_text_from_pdf(str(pdf_path))

    chunks = []
    page_map = []

    for page in pages:
        cleaned = clean_text(page["text"])
        if not cleaned:
            continue

        for chunk in chunk_text(cleaned):
            chunks.append(chunk)
            page_map.append(page["page"])

    if not chunks:
        raise RuntimeError("No chunks extracted from PDF")

    # ---------- INSERT CHUNKS ----------
    conn = get_user_db_connection(user_context)
    cursor = conn.cursor()

    for page_num, chunk in zip(page_map, chunks):
        cursor.execute(
            f"INSERT INTO {table_name} (page_num, text) VALUES (%s, %s)",
            (page_num, chunk)
        )

    conn.commit()
    cursor.close()
    conn.close()

    # ---------- EMBEDDINGS ----------
    embeddings = model.encode(chunks, show_progress_bar=True)
    embeddings = np.asarray(embeddings, dtype="float32")

    dim = embeddings.shape[1]

   # ================================
    # 7️⃣ USER + PDF SCOPED FAISS
    # ================================
    user_faiss_dir = FAISS_BASE_DIR / user_context["username"]
    user_faiss_dir.mkdir(parents=True, exist_ok=True)

    faiss_index_path = user_faiss_dir / f"pdf_{document_id}.index"

    index = faiss.IndexFlatL2(dim)
    index.add(embeddings)
    faiss.write_index(index, str(faiss_index_path))
    

    #Return metadata
    return {
        "document_id":document_id,
        "chunks_added":len(chunks),
        "faiss_index":str(faiss_index_path)
    }
