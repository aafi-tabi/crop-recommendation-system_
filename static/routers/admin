from fastapi import APIRouter, Body, Depends, HTTPException
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from ..database import get_db
from ..deps import require_roles
from ..models import Crop, RecommendationCrop, User
from .auth import user_dict

router = APIRouter(prefix="/api/admin", tags=["admin"])
ROLES = ("farmer", "expert", "admin")
admin_only = require_roles("admin")


# ---------- users (FR-8) ----------
@router.get("/users")
def list_users(admin: User = Depends(admin_only), db: Session = Depends(get_db)):
    return [user_dict(u) for u in db.scalars(select(User).order_by(User.user_id)).all()]


@router.put("/users/{user_id}/role")
def change_role(user_id: int, payload: dict = Body(...), admin: User = Depends(admin_only),
                db: Session = Depends(get_db)):
    role = str(payload.get("role", ""))
    if role not in ROLES:
        raise HTTPException(400, ["Role must be farmer, expert or admin."])
    user = db.get(User, user_id)
    if user is None:
        raise HTTPException(404, ["User not found."])
    if user.user_id == admin.user_id:
        raise HTTPException(400, ["You cannot change your own role."])
    user.role = role
    db.commit()
    return user_dict(user)


@router.delete("/users/{user_id}")
def delete_user(user_id: int, admin: User = Depends(admin_only), db: Session = Depends(get_db)):
    user = db.get(User, user_id)
    if user is None:
        raise HTTPException(404, ["User not found."])
    if user.user_id == admin.user_id:
        raise HTTPException(400, ["You cannot delete your own account."])
    db.delete(user)
    db.commit()
    return {"message": "User deleted."}


# ---------- crops (FR-9) ----------
def crop_dict(c: Crop, used: int = 0):
    return {"crop_id": c.crop_id, "name": c.name, "description": c.description, "times_recommended": used}


@router.get("/crops")
def list_crops(admin: User = Depends(admin_only), db: Session = Depends(get_db)):
    counts = dict(db.execute(select(RecommendationCrop.crop_id, func.count())
                             .group_by(RecommendationCrop.crop_id)).all())
    return [crop_dict(c, counts.get(c.crop_id, 0))
            for c in db.scalars(select(Crop).order_by(Crop.name)).all()]


def _clean_crop(payload: dict):
    name = str(payload.get("name", "")).strip().lower()
    description = str(payload.get("description", "")).strip()
    if not name:
        raise HTTPException(400, ["Crop name is required."])
    if len(name) > 100:
        raise HTTPException(400, ["Crop name is too long."])
    return name, description


@router.post("/crops")
def add_crop(payload: dict = Body(...), admin: User = Depends(admin_only), db: Session = Depends(get_db)):
    name, description = _clean_crop(payload)
    if db.scalar(select(Crop).where(Crop.name == name)):
        raise HTTPException(400, ["A crop with this name already exists."])
    crop = Crop(name=name, description=description)
    db.add(crop)
    db.commit()
    return crop_dict(crop)


@router.put("/crops/{crop_id}")
def update_crop(crop_id: int, payload: dict = Body(...), admin: User = Depends(admin_only),
                db: Session = Depends(get_db)):
    crop = db.get(Crop, crop_id)
    if crop is None:
        raise HTTPException(404, ["Crop not found."])
    name, description = _clean_crop(payload)
    clash = db.scalar(select(Crop).where(Crop.name == name, Crop.crop_id != crop_id))
    if clash:
        raise HTTPException(400, ["A crop with this name already exists."])
    crop.name, crop.description = name, description
    db.commit()
    return crop_dict(crop)


@router.delete("/crops/{crop_id}")
def delete_crop(crop_id: int, admin: User = Depends(admin_only), db: Session = Depends(get_db)):
    crop = db.get(Crop, crop_id)
    if crop is None:
        raise HTTPException(404, ["Crop not found."])
    used = db.scalar(select(func.count()).select_from(RecommendationCrop)
                     .where(RecommendationCrop.crop_id == crop_id))
    if used:
        raise HTTPException(409, [f"This crop is used in {used} saved recommendation(s) and cannot be deleted."])
    db.delete(crop)
    db.commit()
    return {"message": "Crop deleted."}
