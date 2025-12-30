import faiss
import numpy as np
from sentence_transformers import SentenceTransformer
from pathlib import Path
from db.db import get_user_db_connection

#resolve project root 
# parents[0] → /home/kaustav/Project/PdfProject/app/retrieval
# parents[1] → /home/kaustav/Project/PdfProject/app
# parents[2] → /home/kaustav/Project/PdfProject   ← THIS
# parents[3] → /home/kaustav/Project

model = SentenceTransformer("all-MiniLM-L6-v2", device="cpu")
def search_pages(
    query:str,
    user_context:dict,
    document_id:str,
    top_k = 10
):
    """
    Search inside one pdf for one user
    Returns: (sorted_pages, results)
    """
    
    PROJECT_ROOT = Path(__file__).resolve().parents[1]
    FAISS_BASE_DIR = PROJECT_ROOT / "faiss_data"
    
    faiss_index_path = (
        FAISS_BASE_DIR
        / user_context["username"]
        / f"pdf_{document_id}.index"
    )
    
    if not faiss_index_path.exists():
        raise FileNotFoundError(
            f"Faiss index not found for document {document_id}"
        )
        
    index = faiss.read_index(str(faiss_index_path))
    
    #Embed query
    query_vec = model.encode([query]).astype("float32")
    
    distances, indices = index.search(query_vec, top_k)
    
    if indices.size == 0:
        return [], []
    
    table_name = f"pdf_{document_id}_chunks"
    
    conn = get_user_db_connection(user_context)
    cursor = conn.cursor()
    
    
    pages = set()
    results = []
    
    try:
        for idx in indices[0]:
            if idx < 0:
                continue
            chunk_id = int(idx+1)
            
            cursor.execute(
                f"""
                SELECT page_num, text
                FROM {table_name}
                WHERE id = %s
                """,
                (chunk_id,)
            )
            
            row = cursor.fetchone()
            if row:
                pages.add(row["page_num"])
                results.append(row)
                
    finally:
        cursor.close()
        conn.close()
        
    return sorted(pages), results
