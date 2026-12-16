"""Authentication and role checks. Permissions are enforced here on the server (NFR-2),
not just by hiding buttons in the browser."""
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from .database import get_db
from .models import User
from .security import decode_token

bearer = HTTPBearer(auto_error=False)


def current_user(cred: HTTPAuthorizationCredentials = Depends(bearer),
                 db: Session = Depends(get_db)) -> User:
    if cred is None:
        raise HTTPException(401, "Please log in.")
    payload = decode_token(cred.credentials)
    if not payload:
        raise HTTPException(401, "Session expired. Please log in again.")
    user = db.get(User, int(payload["sub"]))
    if user is None:
        raise HTTPException(401, "Account no longer exists.")
    return user  # role is always read from the database, never trusted from the token


def require_roles(*roles):
    def checker(user: User = Depends(current_user)) -> User:
        if user.role not in roles:
            raise HTTPException(403, "Access denied for your role.")
        return user
    return checker
