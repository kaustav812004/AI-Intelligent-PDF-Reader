import pymysql
from pathlib import Path
from dotenv import load_dotenv
import os 

PROJECT_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(PROJECT_ROOT/ ".env")

def get_user_db_connection(user_context:dict):
    return pymysql.connect(
       host=os.getenv("MYSQL_HOST"),
       port=int(os.getenv("MYSQL_PORT", 3306)),
       user=user_context["db_user"],
       password=user_context["db_password"],
       database=user_context["db_name"],
       cursorclass=pymysql.cursors.DictCursor,
       autocommit=True
    )