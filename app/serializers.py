"""Turn database objects into plain dicts for the API."""
from .models import Recommendation


def recommendation_dict(rec: Recommendation, include_farmer=False):
    s = rec.soil
    data = {
        "recommendation_id": rec.recommendation_id,
        "created_at": rec.created_at.strftime("%Y-%m-%d %H:%M"),
        "soil": {"N": s.n, "P": s.p, "K": s.k, "ph": s.ph, "temperature": s.temperature,
                 "humidity": s.humidity, "rainfall": s.rainfall},
        "crops": [{"name": rc.crop.name, "description": rc.crop.description, "score": rc.score}
                  for rc in rec.crops],
        "advice": [{"advice_id": a.advice_id, "text": a.text, "expert": a.expert.name,
                    "created_at": a.created_at.strftime("%Y-%m-%d %H:%M")} for a in rec.advice],
    }
    if include_farmer:
        data["farmer"] = s.user.name
    return data
