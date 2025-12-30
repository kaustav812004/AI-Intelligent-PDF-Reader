from db.db import get_db_connection

def get_page_content(page_num:int, document_id: int | None = None):
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            if document_id:
                cursor.execute(
                    """
                    SELECT page_num, text
                    FROM chunks
                    WHERE page_num = %s AND document_id = %s
                    ORDER BY id
                    """,
                    (page_num, document_id)
                )
            else:
                cursor.execute(
                    """
                    SELECT page_num, text
                    FROM chunks
                    WHERE page_num = %s
                    ORDER BY id
                    """,
                    (page_num,)
                )
            return cursor.fetchall()
    finally:
        conn.close()