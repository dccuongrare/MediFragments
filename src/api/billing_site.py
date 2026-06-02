"""Site 2 — Mảnh M2 Thanh toán | Cổng 8002"""
import os
os.environ.setdefault("SITE_ROLE", "billing")

from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException, Depends
from sqlalchemy import text, select, func
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel
from typing import Optional

from database.db import get_db, init_db, FragmentBilling


class ManhThanhToan(BaseModel):
    patient_id: int
    full_name: Optional[str] = None
    address: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    insurance_id: Optional[str] = None
    insurance_provider: Optional[str] = None
    billing_balance: Optional[float] = None
    class Config: from_attributes = True


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    yield

app = FastAPI(title="MediFragment — Site Thanh toán (Site 2)", lifespan=lifespan)


@app.get("/health")
async def health(db: AsyncSession = Depends(get_db)):
    try:
        await db.execute(text("SELECT 1"))
        cnt = (await db.execute(select(func.count()).select_from(FragmentBilling))).scalar()
        return {"status": "healthy", "site": "billing", "records": cnt}
    except Exception as e:
        return {"status": "down", "site": "billing", "error": str(e)}


@app.get("/fragment/billing/{patient_id}", response_model=ManhThanhToan)
async def get_billing(patient_id: int, db: AsyncSession = Depends(get_db)):
    r = (await db.execute(
        select(FragmentBilling).where(FragmentBilling.patient_id == patient_id)
    )).scalars().first()
    if not r:
        raise HTTPException(404, f"Bệnh nhân {patient_id} không có trong M2")
    return ManhThanhToan.model_validate(r)


@app.post("/fragment/billing/", response_model=ManhThanhToan, status_code=201)
async def create_billing(data: dict, db: AsyncSession = Depends(get_db)):
    data.pop("created_at", None)
    r = FragmentBilling(**data)
    db.add(r)
    await db.commit()
    await db.refresh(r)
    return ManhThanhToan.model_validate(r)


@app.get("/fragment/billing/", response_model=list[ManhThanhToan])
async def list_billing(limit: int = 20, offset: int = 0, db: AsyncSession = Depends(get_db)):
    rows = (await db.execute(select(FragmentBilling).limit(limit).offset(offset))).scalars().all()
    return [ManhThanhToan.model_validate(r) for r in rows]


@app.get("/fragment/stats")
async def stats(db: AsyncSession = Depends(get_db)):
    cnt = (await db.execute(select(func.count()).select_from(FragmentBilling))).scalar()
    return {"fragment": "M2_ThanhToan", "total_records": cnt,
            "attributes": ["patient_id","full_name","address","phone",
                           "email","insurance_id","insurance_provider","billing_balance"]}
