from fastapi import APIRouter, Body, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from .. import ml_service
from ..database import get_db
from ..deps import require_roles
from ..models import Crop, Recommendation, RecommendationCrop, SoilData, User
from ..serializers import recommendation_dict

router = APIRouter(prefix="/api", tags=["farmer"])


@router.post("/recommend")  # FR-3, FR-4, FR-5, FR-6
def recommend(values: dict = Body(...), user: User = Depends(require_roles("farmer")),
              db: Session = Depends(get_db)):
    clean, errors = ml_service.validate(values)
    if errors:  # invalid input is never predicted or saved
        raise HTTPException(400, errors)

    top3 = ml_service.predict_top3(clean)

    soil = SoilData(user_id=user.user_id, n=clean["N"], p=clean["P"], k=clean["K"], ph=clean["ph"],
                    temperature=clean["temperature"], humidity=clean["humidity"],
                    rainfall=clean["rainfall"])
    rec = Recommendation(soil=soil)
    for item in top3:
        crop = db.scalar(select(Crop).where(Crop.name == item["crop"]))
        if crop is None:  # crop removed by admin: recreate it so the result is still saved
            crop = Crop(name=item["crop"], description="")
            db.add(crop)
            db.flush()
        rec.crops.append(RecommendationCrop(crop=crop, score=item["score"]))
    db.add(rec)
    db.commit()
    db.refresh(rec)
    return recommendation_dict(rec)


@router.get("/history")  # FR-6
def history(user: User = Depends(require_roles("farmer")), db: Session = Depends(get_db)):
    recs = db.scalars(
        select(Recommendation).join(SoilData).where(SoilData.user_id == user.user_id)
        .order_by(Recommendation.created_at.desc(), Recommendation.recommendation_id.desc())
    ).all()
    return [recommendation_dict(r) for r in recs]
