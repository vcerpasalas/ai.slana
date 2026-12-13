import os
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from . import thermal
from .db import Base, SessionLocal, engine, get_db
from .em110 import SOURCE
from .estimator import estimator
from .models import Assessment, Category, ClimateZone, Material
from .schemas import (
    AssessmentIn, AssessmentOut, CategoryOut, ClimateZoneOut, EstimateIn, EstimateOut, MaterialOut,
)
from .seed import seed


def train_estimator(db: Session) -> None:
    rows = db.scalars(select(Material).options(selectinload(Material.category))).all()
    estimator.fit(
        [m.density_kg_m3 for m in rows],
        [m.category.name for m in rows],
        [m.conductivity_w_mk for m in rows],
    )


_ready = False


def ensure_ready() -> None:
    """Create tables, seed data and train the estimator once per process.

    Runs at startup, and again on the first request in case the host
    (for example a serverless platform) skips startup events.
    """
    global _ready
    if _ready:
        return
    Base.metadata.create_all(engine)
    with SessionLocal() as db:
        seed(db)
        train_estimator(db)
    _ready = True


@asynccontextmanager
async def lifespan(app: FastAPI):
    ensure_ready()
    yield


app = FastAPI(title="Aislana API", version="0.1.0", lifespan=lifespan)
@app.middleware("http")
async def ready_middleware(request, call_next):
    ensure_ready()
    return await call_next(request)


app.add_middleware(
    CORSMiddleware,
    allow_origins=os.getenv("CORS_ORIGINS", "http://localhost:4200").split(","),
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
def health():
    return {"status": "ok"}


@app.get("/api/climate-zones", response_model=list[ClimateZoneOut])
def climate_zones(db: Session = Depends(get_db)):
    return db.scalars(select(ClimateZone).order_by(ClimateZone.id)).all()


@app.get("/api/categories", response_model=list[CategoryOut])
def categories(db: Session = Depends(get_db)):
    return db.scalars(select(Category).order_by(Category.name)).all()


@app.get("/api/materials", response_model=list[MaterialOut])
def materials(q: str | None = None, db: Session = Depends(get_db)):
    stmt = select(Material).options(selectinload(Material.category)).order_by(Material.name)
    if q:
        stmt = stmt.where(Material.name.ilike(f"%{q}%"))
    return db.scalars(stmt).all()


@app.post("/api/estimate-conductivity", response_model=EstimateOut)
def estimate_conductivity(body: EstimateIn):
    if body.category not in estimator.categories:
        raise HTTPException(422, f"Unknown category. Use one of: {', '.join(estimator.categories)}")
    return estimator.estimate(body.density_kg_m3, body.category)


@app.post("/api/assessments", response_model=AssessmentOut)
def create_assessment(body: AssessmentIn, db: Session = Depends(get_db)):
    zone = db.get(ClimateZone, body.climate_zone_id)
    if zone is None:
        raise HTTPException(404, "Climate zone not found")

    estimated, estimate_range, material_id = False, None, None
    if body.material_id is not None:
        material = db.get(Material, body.material_id)
        if material is None:
            raise HTTPException(404, "Material not found")
        name, lam, material_id = material.name, material.conductivity_w_mk, material.id
    else:
        custom = body.custom_material
        name = custom.name
        if custom.conductivity_w_mk is not None:
            lam = custom.conductivity_w_mk
        else:
            if custom.category not in estimator.categories:
                raise HTTPException(422, "Unknown category")
            est = estimator.estimate(custom.density_kg_m3, custom.category)
            lam, estimated = est["conductivity_w_mk"], True
            estimate_range = (est["low"], est["high"])

    result = thermal.assess(body.thickness_mm, lam, zone.id, body.element)
    min_d = thermal.min_thickness_mm(lam, zone.id, body.element)

    row = Assessment(
        material_id=material_id, climate_zone_id=zone.id, element=body.element,
        material_name=name, conductivity_used=lam, conductivity_estimated=estimated,
        thickness_mm=body.thickness_mm, r_value=result.r_value, u_value=result.u_value,
        meets_em110=result.meets_em110,
    )
    db.add(row)
    db.commit()

    d_m = body.thickness_mm / 1000
    trace = [
        f"R = d / λ = {d_m:g} m / {lam:g} W/mK = {result.r_value} m²K/W",
        f"RT = Rsi + R + Rse = {result.rsi} + {result.r_value} + {result.rse} = {result.r_total} m²K/W",
        f"U = 1 / RT = {result.u_value} W/m²K",
        f"EM.110 zone {zone.id} ({zone.name}), {body.element}: U max = {result.u_max} W/m²K "
        f"→ {'PASS' if result.meets_em110 else 'FAIL'}",
    ]

    return AssessmentOut(
        id=row.id, material_name=name, element=body.element,
        climate_zone=ClimateZoneOut.model_validate(zone), thickness_mm=body.thickness_mm,
        conductivity_used=lam, conductivity_estimated=estimated, estimate_range=estimate_range,
        rsi=result.rsi, rse=result.rse, r_value=result.r_value, r_total=result.r_total,
        u_value=result.u_value, u_max=result.u_max, meets_em110=result.meets_em110,
        min_thickness_mm=min_d, formula_trace=trace, source=SOURCE,
    )
