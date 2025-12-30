from fastapi import Header, HTTPException
from api.auth import USERS

def get_user_context(x_user: str = Header(...)):
    """
    Reads user identity from header and returns user_context
    """
    if x_user not in USERS:
        raise HTTPException(401, "Invalid user")
    return USERS[x_user]
