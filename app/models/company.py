from sqlalchemy import String, Integer, Enum, Boolean, DateTime, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from ..db.base import Base
import enum

class CompanyStatus(str, enum.Enum):
    active = "active"
    suspended = "suspended"

class Company(Base):
    __tablename__ = "companies"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    domain_alias: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    status: Mapped[CompanyStatus] = mapped_column(Enum(CompanyStatus), default=CompanyStatus.active, index=True)
    owner_user_id: Mapped[int | None] = mapped_column(Integer, nullable=True, index=True)

    created_at: Mapped[DateTime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[DateTime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    users = relationship("User", back_populates="company")