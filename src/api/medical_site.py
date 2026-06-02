"""Site 1 — Mảnh M1 Y tế | Cổng 8001"""
import os
os.environ.setdefault("SITE_ROLE", "medical")

from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException, Depends
from sqlalchemy import text, select, func
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel
from typing import Optional

from database.db import get_db, init_db, FragmentMedical


class ManhYTe(BaseModel):
    patient_id: int
    full_name: Optional[str] = None
    date_of_birth: Optional[str] = None
    gender: Optional[str] = None
    blood_type: Optional[str] = None
    diagnosis: Optional[str] = None
    treatment_plan: Optional[str] = None
    last_visit_date: Optional[str] = None
    attending_doctor: Optional[str] = None
    class Config: from_attributes = True


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    yield

app = FastAPI(title="MediFragment — Site Y tế (Site 1)", lifespan=lifespan)


@app.get("/health")
async def health(db: AsyncSession = Depends(get_db)):
    try:
        await db.execute(text("SELECT 1"))
        cnt = (await db.execute(select(func.count()).select_from(FragmentMedical))).scalar()
        return {"status": "healthy", "site": "medical", "records": cnt}
    except Exception as e:
        return {"status": "down", "site": "medical", "error": str(e)}


@app.get("/fragment/medical/{patient_id}", response_model=ManhYTe)
async def get_medical(patient_id: int, db: AsyncSession = Depends(get_db)):
    r = (await db.execute(
        select(FragmentMedical).where(FragmentMedical.patient_id == patient_id)
    )).scalars().first()
    if not r:
        raise HTTPException(404, f"Bệnh nhân {patient_id} không có trong M1")
    return ManhYTe.model_validate(r)


@app.get("/fragment/next-id")
async def next_id(db: AsyncSession = Depends(get_db)):
    mx = (await db.execute(select(func.max(FragmentMedical.patient_id)))).scalar() or 0
    return {"next_id": mx + 1}


@app.post("/fragment/medical/", response_model=ManhYTe, status_code=201)
async def create_medical(data: dict, db: AsyncSession = Depends(get_db)):
    data.pop("created_at", None)
    r = FragmentMedical(**data)
    db.add(r)
    await db.commit()
    await db.refresh(r)
    return ManhYTe.model_validate(r)


@app.get("/fragment/medical/", response_model=list[ManhYTe])
async def list_medical(limit: int = 20, offset: int = 0, db: AsyncSession = Depends(get_db)):
    rows = (await db.execute(select(FragmentMedical).limit(limit).offset(offset))).scalars().all()
    return [ManhYTe.model_validate(r) for r in rows]


@app.get("/fragment/stats")
async def stats(db: AsyncSession = Depends(get_db)):
    cnt = (await db.execute(select(func.count()).select_from(FragmentMedical))).scalar()
    return {"fragment": "M1_YTe", "total_records": cnt,
            "attributes": ["patient_id","full_name","date_of_birth","gender",
                           "blood_type","diagnosis","treatment_plan",
                           "last_visit_date","attending_doctor"]}
