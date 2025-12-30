from fastapi import APIRouter, UploadFile, Depends
from pathlib import Path
from api.dependencies import get_user_context
from build_index import build_index_for_pdf

router = APIRouter()

UPLOAD_DIR = Path("data")
UPLOAD_DIR.mkdir(exist_ok=True)

@router.post("/upload")
def upload_pdf(
    file: UploadFile,
    user_context=Depends(get_user_context)
):
    pdf_path = UPLOAD_DIR / file.filename
    with open(pdf_path, "wb") as f:
        f.write(file.file.read())

    result = build_index_for_pdf(pdf_path, user_context)
    return result
