from fastapi import APIRouter, Body, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..database import get_db
from ..deps import require_roles
from ..models import Advice, Recommendation, User
from ..serializers import recommendation_dict

router = APIRouter(prefix="/api/expert", tags=["expert"])


@router.get("/recommendations")  # FR-7: view recommendations
def all_recommendations(user: User = Depends(require_roles("expert")), db: Session = Depends(get_db)):
    recs = db.scalars(select(Recommendation)
                      .order_by(Recommendation.created_at.desc(), Recommendation.recommendation_id.desc())).all()
    return [recommendation_dict(r, include_farmer=True) for r in recs]


@router.post("/advice")  # FR-7: add advice
def add_advice(payload: dict = Body(...), user: User = Depends(require_roles("expert")),
               db: Session = Depends(get_db)):
    text = str(payload.get("text", "")).strip()
    if not text:
        raise HTTPException(400, ["Advice cannot be empty."])
    if len(text) > 2000:
        raise HTTPException(400, ["Advice is too long (maximum 2000 characters)."])
    try:
        rid = int(payload.get("recommendation_id"))
    except (TypeError, ValueError):
        raise HTTPException(400, ["Select a recommendation."])
    rec = db.get(Recommendation, rid)
    if rec is None:
        raise HTTPException(404, ["Recommendation not found."])
    db.add(Advice(recommendation_id=rid, expert_id=user.user_id, text=text))
    db.commit()
    db.refresh(rec)
    return recommendation_dict(rec, include_farmer=True)
