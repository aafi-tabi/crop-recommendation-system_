"""Creates the starting data: crop information, one admin and one expert account."""
import os

from sqlalchemy import select
from sqlalchemy.orm import Session

from .models import Crop, User
from .security import hash_password

CROPS = {
    "rice": "Staple cereal grown in warm, wet conditions. Needs high rainfall and humidity.",
    "maize": "Versatile cereal used for food and fodder. Grows well in warm weather with moderate rain.",
    "chickpea": "Cool-season legume that fixes nitrogen. Prefers drier conditions and well-drained soil.",
    "kidneybeans": "Protein-rich legume that grows best in mild temperatures with moderate rainfall.",
    "pigeonpeas": "Drought-tolerant legume suited to warm climates and lighter soils.",
    "mothbeans": "Hardy, drought-tolerant legume suited to hot, dry regions.",
    "mungbean": "Fast-growing warm-season legume with moderate water needs.",
    "blackgram": "Warm, humid season pulse that enriches the soil with nitrogen.",
    "lentil": "Cool-season pulse that thrives in moderate temperatures and low rainfall.",
    "pomegranate": "Fruit tree tolerant of heat and dry spells; needs well-drained soil.",
    "banana": "Tropical fruit needing high humidity, warmth and plenty of potassium.",
    "mango": "Tropical fruit tree that prefers a warm climate with a distinct dry period.",
    "grapes": "Vine fruit that likes warm, dry summers and well-drained soil.",
    "watermelon": "Warm-season fruit needing high temperatures and sandy, well-drained soil.",
    "muskmelon": "Warm-season fruit needing plenty of sunshine and moderate humidity.",
    "apple": "Temperate fruit tree needing cooler temperatures and good rainfall.",
    "orange": "Citrus fruit tree that prefers mild, subtropical conditions.",
    "papaya": "Fast-growing tropical fruit needing warmth, humidity and regular rain.",
    "coconut": "Tropical palm needing high humidity, heat and abundant rainfall.",
    "cotton": "Fibre crop that needs a long warm season and moderate rainfall.",
    "jute": "Fibre crop grown in hot, humid, high-rainfall regions.",
    "coffee": "Perennial shrub preferring warm, humid conditions with steady rainfall.",
}

# The defaults are convenient for a local classroom demo. For a public
# deployment, set ADMIN_PASSWORD and EXPERT_PASSWORD as hosting secrets before
# the first database initialization. Never publish those values.
DEFAULT_ACCOUNTS = [
    ("Administrator", os.getenv("ADMIN_EMAIL", "admin@crop.app"),
     os.getenv("ADMIN_PASSWORD", "Admin@123"), "admin"),
    ("Dr. Expert", os.getenv("EXPERT_EMAIL", "expert@crop.app"),
     os.getenv("EXPERT_PASSWORD", "Expert@123"), "expert"),
]


def seed(db: Session):
    existing = {c.name for c in db.scalars(select(Crop)).all()}
    for name, desc in CROPS.items():
        if name not in existing:
            db.add(Crop(name=name, description=desc))
    for name, email, password, role in DEFAULT_ACCOUNTS:
        if not db.scalar(select(User).where(User.email == email)):
            db.add(User(name=name, email=email, password_hash=hash_password(password), role=role))
    db.commit()
