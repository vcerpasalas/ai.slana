from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator


class CategoryOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    is_low_carbon: bool


class MaterialOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    category: CategoryOut
    density_kg_m3: float
    conductivity_w_mk: float
    specific_heat: float | None
    is_local: bool
    source_ref: str | None


class ClimateZoneOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    u_max_wall_em110: float
    u_max_roof_em110: float
    u_max_floor_em110: float


class EstimateIn(BaseModel):
    density_kg_m3: float = Field(gt=0, le=5000)
    category: str


class EstimateOut(BaseModel):
    conductivity_w_mk: float
    low: float
    high: float
    trained_on: int
    method: str


class CustomMaterial(BaseModel):
    name: str = Field(min_length=1, max_length=150)
    density_kg_m3: float = Field(gt=0, le=5000)
    category: str
    # Leave empty to let the AI estimate it
    conductivity_w_mk: float | None = Field(default=None, gt=0, le=10)


class AssessmentIn(BaseModel):
    material_id: int | None = None
    custom_material: CustomMaterial | None = None
    thickness_mm: float = Field(gt=0, le=2000)
    climate_zone_id: int = Field(ge=1, le=9)
    element: Literal["wall", "roof", "floor"]

    @model_validator(mode="after")
    def one_material(self):
        if (self.material_id is None) == (self.custom_material is None):
            raise ValueError("Send either material_id or custom_material, not both")
        return self


class AssessmentOut(BaseModel):
    id: int
    material_name: str
    element: str
    climate_zone: ClimateZoneOut
    thickness_mm: float
    conductivity_used: float
    conductivity_estimated: bool
    estimate_range: tuple[float, float] | None
    rsi: float
    rse: float
    r_value: float
    r_total: float
    u_value: float
    u_max: float
    meets_em110: bool
    min_thickness_mm: float
    formula_trace: list[str]
    source: str
