import re

from fastapi import APIRouter, Body, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..database import get_db
from ..deps import current_user
from ..models import User
from ..security import create_token, hash_password, verify_password

router = APIRouter(prefix="/api/auth", tags=["auth"])
EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def user_dict(u: User):
    return {"user_id": u.user_id, "name": u.name, "email": u.email, "role": u.role}


@router.post("/register")  # FR-1: registration always creates a farmer account
def register(payload: dict = Body(...), db: Session = Depends(get_db)):
    name = str(payload.get("name", "")).strip()
    email = str(payload.get("email", "")).strip().lower()
    password = str(payload.get("password", ""))
    errors = []
    if len(name) < 2:
        errors.append("Name must be at least 2 characters.")
    if not EMAIL.match(email):
        errors.append("Enter a valid email address.")
    if len(password) < 6:
        errors.append("Password must be at least 6 characters.")
    if errors:
        raise HTTPException(400, errors)
    if db.scalar(select(User).where(User.email == email)):
        raise HTTPException(400, ["This email is already registered."])
    user = User(name=name, email=email, password_hash=hash_password(password), role="farmer")
    db.add(user)
    db.commit()
    return {"message": "Account created. You can log in now."}


@router.post("/login")  # FR-2
def login(payload: dict = Body(...), db: Session = Depends(get_db)):
    email = str(payload.get("email", "")).strip().lower()
    password = str(payload.get("password", ""))
    user = db.scalar(select(User).where(User.email == email))
    # same message for wrong email and wrong password (see sequence diagram assumptions)
    if not user or not verify_password(password, user.password_hash):
        raise HTTPException(401, "Invalid email or password.")
    return {"token": create_token(user.user_id, user.role), "user": user_dict(user)}


@router.get("/me")
def me(user: User = Depends(current_user)):
    return user_dict(user)
