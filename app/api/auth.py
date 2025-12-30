from fastapi import APIRouter, HTTPException
from db.provision import provision_user

router = APIRouter()

# TEMP: in-memory store (replace with DB later)
USERS = {}

@router.post("/signup")
def signup(username: str, password: str):
    if username in USERS:
        raise HTTPException(400, "User already exists")

    user_context = provision_user(username, password)
    USERS[username] = user_context
    return {"message": "User created", "username": username}

@router.post("/login")
def login(username: str):
    if username not in USERS:
        raise HTTPException(404, "User not found")
    return USERS[username]   # later: JWT
