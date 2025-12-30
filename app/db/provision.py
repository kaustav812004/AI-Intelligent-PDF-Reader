import pymysql
import os
from dotenv import load_dotenv
from pathlib import Path

# Load env
PROJECT_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(PROJECT_ROOT / ".env")


def get_admin_connection():
    """
    Connect as MySQL ADMIN (app_admin / root)
    Used ONLY for provisioning
    """
    return pymysql.connect(
        host=os.getenv("MYSQL_HOST"),
        port=int(os.getenv("MYSQL_PORT", 3306)),
        user=os.getenv("MYSQL_ADMIN_USER"),
        password=os.getenv("MYSQL_ADMIN_PASSWORD"),
        cursorclass=pymysql.cursors.DictCursor,
        autocommit=True
    )


def provision_user(username: str, user_password: str):
    db_name = f"user_{username}_db"
    db_user = f"{username}_user"

    admin_conn = get_admin_connection()
    cursor = admin_conn.cursor()

    try:
        # 1️⃣ Create database
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS {db_name}")

        # 2️⃣ Drop user if exists (NO placeholders here)
        cursor.execute(f"DROP USER IF EXISTS '{db_user}'@'%'")

        # 3️⃣ Create user (NO f-string, NO quotes around %)
        cursor.execute(
            "CREATE USER %s@%s IDENTIFIED WITH mysql_native_password BY %s",
            (db_user, "%", user_password)
        )

        # 4️⃣ Grant privileges
        cursor.execute(
            f"GRANT ALL PRIVILEGES ON {db_name}.* TO '{db_user}'@'%'"
        )

        # 5️⃣ Apply
        cursor.execute("FLUSH PRIVILEGES")

    finally:
        cursor.close()
        admin_conn.close()

    return {
        "username": username,
        "db_name": db_name,
        "db_user": db_user,
        "db_password": user_password
    }
