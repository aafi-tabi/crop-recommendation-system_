"""Database tables. They match section 8.2 of the project documentation and the class diagram."""
from datetime import datetime, timezone

from sqlalchemy import DateTime, Float, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .database import Base


def now():
    return datetime.now(timezone.utc).replace(tzinfo=None)


class User(Base):
    __tablename__ = "Users"
    user_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(100))
    email: Mapped[str] = mapped_column(String(150), unique=True, index=True)
    password_hash: Mapped[str] = mapped_column(String(255))
    role: Mapped[str] = mapped_column(String(20), default="farmer")  # farmer | expert | admin

    soil_records = relationship("SoilData", back_populates="user", cascade="all, delete-orphan")
    advice_given = relationship("Advice", back_populates="expert", cascade="all, delete-orphan")


class SoilData(Base):
    __tablename__ = "SoilData"
    soil_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("Users.user_id"))
    n: Mapped[float] = mapped_column(Float)
    p: Mapped[float] = mapped_column(Float)
    k: Mapped[float] = mapped_column(Float)
    ph: Mapped[float] = mapped_column(Float)
    temperature: Mapped[float] = mapped_column(Float)
    humidity: Mapped[float] = mapped_column(Float)
    rainfall: Mapped[float] = mapped_column(Float)

    user = relationship("User", back_populates="soil_records")
    recommendation = relationship("Recommendation", back_populates="soil", uselist=False,
                                  cascade="all, delete-orphan")


class Recommendation(Base):
    __tablename__ = "Recommendations"
    recommendation_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    soil_id: Mapped[int] = mapped_column(ForeignKey("SoilData.soil_id"))
    created_at: Mapped[datetime] = mapped_column(DateTime, default=now)

    soil = relationship("SoilData", back_populates="recommendation")
    crops = relationship("RecommendationCrop", back_populates="recommendation",
                         cascade="all, delete-orphan", order_by="RecommendationCrop.score.desc()")
    advice = relationship("Advice", back_populates="recommendation", cascade="all, delete-orphan",
                          order_by="Advice.created_at")


class Crop(Base):
    __tablename__ = "Crops"
    crop_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(100), unique=True)
    description: Mapped[str] = mapped_column(Text, default="")


class RecommendationCrop(Base):
    __tablename__ = "RecommendationCrops"
    __table_args__ = (UniqueConstraint("recommendation_id", "crop_id"),)
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    recommendation_id: Mapped[int] = mapped_column(ForeignKey("Recommendations.recommendation_id"))
    crop_id: Mapped[int] = mapped_column(ForeignKey("Crops.crop_id"))
    score: Mapped[float] = mapped_column(Float)

    recommendation = relationship("Recommendation", back_populates="crops")
    crop = relationship("Crop")


class Advice(Base):
    __tablename__ = "Advice"
    advice_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    recommendation_id: Mapped[int] = mapped_column(ForeignKey("Recommendations.recommendation_id"))
    expert_id: Mapped[int] = mapped_column(ForeignKey("Users.user_id"))
    text: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=now)

    recommendation = relationship("Recommendation", back_populates="advice")
    expert = relationship("User", back_populates="advice_given")
