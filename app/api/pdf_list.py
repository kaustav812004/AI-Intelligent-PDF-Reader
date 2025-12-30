from fastapi import APIRouter, Depends
from api.dependencies import get_user_context
from db.db import get_user_db_connection

router = APIRouter(prefix="/pdf", tags=["PDF"])

@router.get("/list")
def list_pdfs(user_context=Depends(get_user_context)):
    conn = get_user_db_connection(user_context)
    cursor = conn.cursor()

    cursor.execute("SELECT id, filename FROM documents")
    docs = cursor.fetchall()

    cursor.close()
    conn.close()

    return docs
