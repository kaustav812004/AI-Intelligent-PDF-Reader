from fastapi import FastAPI
from api import auth, pdf, search, pdf_list

app = FastAPI(title="Pdf Ai Backend")

app.include_router(auth.router, prefix="/auth")
app.include_router(pdf.router, prefix="/pdf")
app.include_router(search.router, prefix="/search")
app.include_router(pdf_list.router)
