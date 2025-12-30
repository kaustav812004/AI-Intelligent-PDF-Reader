from pathlib import Path
from build_index import build_index_for_pdf

user_context = {
    "username":"testuser1",
    "db_name":"user_testuser1_db",
    "db_user":"testuser1_user",
    "db_password":"TestUser@123"
}

pdf_path = Path("data/sample.pdf")

result = build_index_for_pdf(pdf_path, user_context)

print(result)