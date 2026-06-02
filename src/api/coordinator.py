"""Site 0 — Coordinator | Cổng 8000"""
import os
os.environ.setdefault("SITE_ROLE", "coordinator")

import json, time, httpx, asyncio
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException, Depends
from sqlalchemy import text, select
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel
from typing import Optional, List

from database.db import get_db, init_db, GlobalCatalog, SessionLocal
from algorithm.bea import run_hospital_bea

M_SITE  = "http://localhost:8001"
B_SITE  = "http://localhost:8002"
TIMEOUT = 3.0


# ── Pydantic models ────────────────────────────────────
class QueryResponse(BaseModel):
    success: bool
    data: Optional[dict] = None
    source: str
    time_ms: float
    fragment: str

class HealthResponse(BaseModel):
    status: str
    site: str
    db_connected: bool
    message: str

class CreatePatientRequest(BaseModel):
    full_name: str
    date_of_birth: Optional[str] = None
    gender: Optional[str] = None
    address: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    blood_type: Optional[str] = None
    diagnosis: Optional[str] = None
    treatment_plan: Optional[str] = None
    last_visit_date: Optional[str] = None
    attending_doctor: Optional[str] = None
    insurance_id: Optional[str] = None
    insurance_provider: Optional[str] = None
    billing_balance: Optional[float] = 0.0


# ── Startup ────────────────────────────────────────────
@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    await _seed_catalog()
    yield

app = FastAPI(
    title="MediFragment — Coordinator (Site 0)",
    description="Phân mảnh Dọc Hồ sơ Bệnh nhân | Bond Energy Algorithm",
    version="1.0.0",
    lifespan=lifespan,
)


async def _seed_catalog():
    async with SessionLocal() as db:
        r = await db.execute(select(GlobalCatalog))
        if r.scalars().first():
            return
        db.add(GlobalCatalog(fragment="M1_YTe", site_url=M_SITE,
            attrs=json.dumps(["PatientID","FullName","DateOfBirth","Gender","BloodType",
                              "Diagnosis","TreatmentPlan","LastVisitDate","AttendingDoctor"])))
        db.add(GlobalCatalog(fragment="M2_ThanhToan", site_url=B_SITE,
            attrs=json.dumps(["PatientID","FullName","Address","Phone","Email",
                              "InsuranceID","InsuranceProvider","BillingBalance"])))
        await db.commit()


# ── Health ─────────────────────────────────────────────
@app.get("/health", response_model=HealthResponse)
async def health(db: AsyncSession = Depends(get_db)):
    try:
        await db.execute(text("SELECT 1"))
        return HealthResponse(status="healthy", site="coordinator",
                              db_connected=True, message="Coordinator đang hoạt động.")
    except Exception as e:
        return HealthResponse(status="down", site="coordinator",
                              db_connected=False, message=str(e))


# ── GET /patients/{id} — JOIN M1 + M2 ─────────────────
@app.get("/patients/{patient_id}", response_model=QueryResponse)
async def get_full(patient_id: int):
    t0 = time.time()
    m_data, b_data, errors = None, None, []

    async with httpx.AsyncClient(timeout=TIMEOUT) as c:
        results = await asyncio.gather(
            c.get(f"{M_SITE}/fragment/medical/{patient_id}"),
            c.get(f"{B_SITE}/fragment/billing/{patient_id}"),
            return_exceptions=True,
        )

    for i, r in enumerate(results):
        site = "Y tế" if i == 0 else "Thanh toán"
        if isinstance(r, Exception):
            errors.append(f"Site {site} không khả dụng")
        elif r.status_code == 200:
            if i == 0: m_data = r.json()
            else:       b_data = r.json()

    if not m_data and not b_data:
        raise HTTPException(404, f"Không tìm thấy bệnh nhân {patient_id}")

    merged = {"patient_id": patient_id}
    if m_data: merged.update(m_data)
    if b_data:  merged.update({k: v for k, v in b_data.items() if k != "patient_id"})
    if errors:  merged["_canh_bao"] = errors

    return QueryResponse(success=not errors, data=merged,
                         source="coordinator (JOIN M1+M2)",
                         time_ms=round((time.time()-t0)*1000, 2),
                         fragment="M1_YTe + M2_ThanhToan")


# ── GET /patients/medical/{id} — chỉ M1 ───────────────
@app.get("/patients/medical/{patient_id}", response_model=QueryResponse)
async def get_medical(patient_id: int):
    t0 = time.time()
    try:
        async with httpx.AsyncClient(timeout=TIMEOUT) as c:
            r = await c.get(f"{M_SITE}/fragment/medical/{patient_id}")
        if r.status_code == 404:
            raise HTTPException(404, "Không tìm thấy trong M1")
        return QueryResponse(success=True, data=r.json(), source=M_SITE,
                             time_ms=round((time.time()-t0)*1000, 2),
                             fragment="M1_YTe")
    except httpx.ConnectError:
        raise HTTPException(503, "⚠️ Site Y tế (Site 1) đang NGỪNG HOẠT ĐỘNG")


# ── GET /patients/billing/{id} — chỉ M2 ───────────────
@app.get("/patients/billing/{patient_id}", response_model=QueryResponse)
async def get_billing(patient_id: int):
    t0 = time.time()
    try:
        async with httpx.AsyncClient(timeout=TIMEOUT) as c:
            r = await c.get(f"{B_SITE}/fragment/billing/{patient_id}")
        if r.status_code == 404:
            raise HTTPException(404, "Không tìm thấy trong M2")
        return QueryResponse(success=True, data=r.json(), source=B_SITE,
                             time_ms=round((time.time()-t0)*1000, 2),
                             fragment="M2_ThanhToan")
    except httpx.ConnectError:
        raise HTTPException(503, "⚠️ Site Thanh toán (Site 2) đang NGỪNG HOẠT ĐỘNG")


# ── POST /patients/ — tạo bệnh nhân ───────────────────
@app.post("/patients/", response_model=QueryResponse, status_code=201)
async def create_patient(p: CreatePatientRequest):
    t0 = time.time()
    async with httpx.AsyncClient(timeout=TIMEOUT) as c:
        pid = (await c.get(f"{M_SITE}/fragment/next-id")).json()["next_id"]
        r1, r2 = await asyncio.gather(
            c.post(f"{M_SITE}/fragment/medical/", json={
                "patient_id": pid, "full_name": p.full_name,
                "date_of_birth": p.date_of_birth, "gender": p.gender,
                "blood_type": p.blood_type, "diagnosis": p.diagnosis,
                "treatment_plan": p.treatment_plan,
                "last_visit_date": p.last_visit_date,
                "attending_doctor": p.attending_doctor,
            }),
            c.post(f"{B_SITE}/fragment/billing/", json={
                "patient_id": pid, "full_name": p.full_name,
                "address": p.address, "phone": p.phone, "email": p.email,
                "insurance_id": p.insurance_id,
                "insurance_provider": p.insurance_provider,
                "billing_balance": p.billing_balance,
            }),
        )
    return QueryResponse(
        success=r1.status_code==201 and r2.status_code==201,
        data={"patient_id": pid, "m1": r1.status_code, "m2": r2.status_code},
        source="coordinator (ghi phân tán)",
        time_ms=round((time.time()-t0)*1000, 2),
        fragment="M1_YTe + M2_ThanhToan")


# ── GET /bea/matrix ────────────────────────────────────
@app.get("/bea/matrix")
async def bea_matrix():
    """Kết quả phân tích Bond Energy Algorithm."""
    kq = run_hospital_bea()
    pct = round((kq.am_sau_bea - kq.am_truoc_bea) / kq.am_truoc_bea * 100, 2) \
          if kq.am_truoc_bea else 0
    return {
        "attributes":           kq.thuoc_tinh,
        "reordered_attributes": kq.thuoc_tinh_sap_xep,
        "global_am_before":     kq.am_truoc_bea,
        "global_am_after":      kq.am_sau_bea,
        "improvement_pct":      pct,
        "split_point_index":    kq.vi_tri_tach,
        "fragment_1":           kq.manh_1,
        "fragment_2":           kq.manh_2,
        "bond_values":          kq.gia_tri_lien_ket,
    }


# ── GET /catalog ───────────────────────────────────────
@app.get("/catalog")
async def catalog(db: AsyncSession = Depends(get_db)):
    rows = (await db.execute(select(GlobalCatalog))).scalars().all()
    return [{"fragment": r.fragment, "site_url": r.site_url,
             "attrs": json.loads(r.attrs)} for r in rows]
