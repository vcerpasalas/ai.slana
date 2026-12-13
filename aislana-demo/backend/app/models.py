"""Tables from the Aislana database plan.

This demo uses the tables needed to assess one material: users, categories, materials,
climate_zones and assessments. material_equivalences, material_offers and suppliers
come in the next iteration (compare alternatives, prices and suppliers).
"""

from datetime import datetime, timezone

from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .db import Base


class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    role: Mapped[str | None] = mapped_column(String(50))
    region: Mapped[str | None] = mapped_column(String(100))


class Category(Base):
    __tablename__ = "categories"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(100), unique=True)
    is_low_carbon: Mapped[bool] = mapped_column(Boolean, default=False)
    materials: Mapped[list["Material"]] = relationship(back_populates="category")


class Material(Base):
    __tablename__ = "materials"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    category_id: Mapped[int] = mapped_column(ForeignKey("categories.id"))
    name: Mapped[str] = mapped_column(String(150))
    density_kg_m3: Mapped[float] = mapped_column(Float)
    conductivity_w_mk: Mapped[float] = mapped_column(Float)
    specific_heat: Mapped[float | None] = mapped_column(Float)  # J/kgK
    is_local: Mapped[bool] = mapped_column(Boolean, default=False)
    source_ref: Mapped[str | None] = mapped_column(String(300))
    category: Mapped[Category] = relationship(back_populates="materials")


class ClimateZone(Base):
    __tablename__ = "climate_zones"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)  # EM.110 zone number 1-9
    name: Mapped[str] = mapped_column(String(100))
    altitude_m: Mapped[float | None] = mapped_column(Float)
    t_min_c: Mapped[float | None] = mapped_column(Float)
    t_max_c: Mapped[float | None] = mapped_column(Float)
    # The plan had one u_max_em110 column; EM.110 gives different limits for walls, roofs and floors.
    u_max_wall_em110: Mapped[float] = mapped_column(Float)
    u_max_roof_em110: Mapped[float] = mapped_column(Float)
    u_max_floor_em110: Mapped[float] = mapped_column(Float)


class Assessment(Base):
    __tablename__ = "assessments"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"))
    material_id: Mapped[int | None] = mapped_column(ForeignKey("materials.id"))
    climate_zone_id: Mapped[int] = mapped_column(ForeignKey("climate_zones.id"))
    # New columns: which element, and the λ actually used (catalog or AI estimate)
    element: Mapped[str] = mapped_column(String(10))  # "wall", "roof" or "floor"
    material_name: Mapped[str] = mapped_column(String(150))
    conductivity_used: Mapped[float] = mapped_column(Float)
    conductivity_estimated: Mapped[bool] = mapped_column(Boolean, default=False)
    thickness_mm: Mapped[float] = mapped_column(Float)
    r_value: Mapped[float] = mapped_column(Float)
    u_value: Mapped[float] = mapped_column(Float)
    meets_em110: Mapped[bool] = mapped_column(Boolean)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
