from datetime import datetime
from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship
from database import Base

class Boss(Base):
    __tablename__ = "bosses"
    id: Mapped[int] = mapped_column(primary_key=True)
    character_id: Mapped[int] = mapped_column(ForeignKey("characters.id", ondelete="CASCADE"), nullable=False)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    max_hp: Mapped[int] = mapped_column(Integer, default=1000, nullable=False)
    hp: Mapped[int] = mapped_column(Integer, default=1000, nullable=False)
    xp_reward: Mapped[int] = mapped_column(Integer, default=250, nullable=False)
    gold_reward: Mapped[int] = mapped_column(Integer, default=100, nullable=False)
    defeated: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    character = relationship("Character", back_populates="bosses")
