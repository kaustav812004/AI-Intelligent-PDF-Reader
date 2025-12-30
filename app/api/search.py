from fastapi import APIRouter, Depends
from api.dependencies import get_user_context
from retrieval.search_pages import search_pages

router = APIRouter()

@router.get("/")
def search(
    query: str,
    document_id: int,
    user_context=Depends(get_user_context)
):
    pages, results = search_pages(
        query=query,
        user_context=user_context,
        document_id=document_id
    )
    return {
        "pages": pages,
        "results": results[:3]
    }
