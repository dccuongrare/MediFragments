"""
Database config — SQLite, mỗi site 1 file .db riêng.
SITE_ROLE: coordinator | medical | billing
"""
import os
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase, mapped_column, Mapped
from sqlalchemy import Integer, String, Text, Numeric, Boolean, DateTime, func
from typing import Optional
from datetime import datetime

# ── Đường dẫn ──────────────────────────────────────────
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "..", "data")
os.makedirs(DATA_DIR, exist_ok=True)

ROLE = os.getenv("SITE_ROLE", "coordinator")

DB_MAP = {
    "coordinator": os.path.join(DATA_DIR, "coordinator.db"),
    "medical":     os.path.join(DATA_DIR, "medical.db"),
    "billing":     os.path.join(DATA_DIR, "billing.db"),
}

engine = create_async_engine(
    f"sqlite+aiosqlite:///{DB_MAP.get(ROLE, DB_MAP['coordinator'])}",
    echo=False,
)
SessionLocal = async_sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)


async def get_db():
    async with SessionLocal() as s:
        yield s


# ── ORM Models ─────────────────────────────────────────
class Base(DeclarativeBase):
    pass


class FragmentMedical(Base):
    """Mảnh M1 — Site 1 (medical.db)"""
    __tablename__ = "fragment_medical"
    patient_id:       Mapped[int]           = mapped_column(Integer, primary_key=True)
    full_name:        Mapped[Optional[str]] = mapped_column(String(200))
    date_of_birth:    Mapped[Optional[str]] = mapped_column(String(20))
    gender:           Mapped[Optional[str]] = mapped_column(String(20))
    blood_type:       Mapped[Optional[str]] = mapped_column(String(10))
    diagnosis:        Mapped[Optional[str]] = mapped_column(Text)
    treatment_plan:   Mapped[Optional[str]] = mapped_column(Text)
    last_visit_date:  Mapped[Optional[str]] = mapped_column(String(20))
    attending_doctor: Mapped[Optional[str]] = mapped_column(String(200))
    created_at:       Mapped[datetime]      = mapped_column(DateTime, default=func.now())


class FragmentBilling(Base):
    """Mảnh M2 — Site 2 (billing.db)"""
    __tablename__ = "fragment_billing"
    patient_id:         Mapped[int]            = mapped_column(Integer, primary_key=True)
    full_name:          Mapped[Optional[str]]  = mapped_column(String(200))
    address:            Mapped[Optional[str]]  = mapped_column(Text)
    phone:              Mapped[Optional[str]]  = mapped_column(String(30))
    email:              Mapped[Optional[str]]  = mapped_column(String(200))
    insurance_id:       Mapped[Optional[str]]  = mapped_column(String(50))
    insurance_provider: Mapped[Optional[str]]  = mapped_column(String(200))
    billing_balance:    Mapped[Optional[float]]= mapped_column(Numeric(12,2))
    created_at:         Mapped[datetime]       = mapped_column(DateTime, default=func.now())


class GlobalCatalog(Base):
    """Danh mục toàn cục — Site 0 (coordinator.db)"""
    __tablename__ = "global_catalog"
    id:          Mapped[int]  = mapped_column(Integer, primary_key=True, autoincrement=True)
    fragment:    Mapped[str]  = mapped_column(String(50), unique=True)
    site_url:    Mapped[str]  = mapped_column(String(200))
    attrs:       Mapped[str]  = mapped_column(Text)
    record_count:Mapped[int]  = mapped_column(Integer, default=0)
    active:      Mapped[bool] = mapped_column(Boolean, default=True)


async def init_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
