"""Starting data for the demo.

Climate zones come straight from EM.110. The material values are typical
reference values (around the ISO 10456 and CIBSE Guide A ranges), not lab results.
Replace them with values from the UCSM research, EM.110 annexes or lab reports,
and write the real source in source_ref.
"""

from sqlalchemy import select
from sqlalchemy.orm import Session

from .em110 import BIOCLIMATIC_ZONES
from .models import Category, ClimateZone, Material

TYPICAL = "Typical reference value (ISO 10456 / CIBSE Guide A range). Replace with a cited source."

CATEGORIES = [
    ("Earth and masonry", False),
    ("Earth based", True),
    ("Wood and boards", True),
    ("Natural fibers", True),
    ("Synthetic and mineral insulation", False),
]

# name, category, density kg/m³, λ W/mK, specific heat J/kgK, is_local
MATERIALS = [
    ("Adobe", "Earth based", 1600, 0.95, 1000, True),
    ("Rammed earth (tapial)", "Earth based", 1900, 1.10, 1000, True),
    ("Fired clay brick", "Earth and masonry", 1800, 0.77, 840, True),
    ("Concrete", "Earth and masonry", 2300, 1.65, 1000, True),
    ("Cement and sand plaster", "Earth and masonry", 1800, 1.00, 1000, True),
    ("Gypsum plasterboard", "Wood and boards", 900, 0.25, 1000, False),
    ("Softwood timber", "Wood and boards", 500, 0.13, 1600, False),
    ("Plywood", "Wood and boards", 500, 0.13, 1600, False),
    ("Wood fiber board", "Wood and boards", 160, 0.040, 2100, False),
    ("Cork board", "Natural fibers", 120, 0.040, 1560, False),
    ("Sheep wool", "Natural fibers", 25, 0.038, 1720, True),
    ("Straw bale", "Natural fibers", 100, 0.065, 1600, True),
    ("Cellulose fiber", "Natural fibers", 50, 0.040, 2000, False),
    ("Mineral wool", "Synthetic and mineral insulation", 30, 0.035, 840, False),
    ("Expanded polystyrene (EPS)", "Synthetic and mineral insulation", 20, 0.036, 1450, False),
]


def seed(db: Session) -> None:
    if db.scalar(select(ClimateZone).limit(1)) is None:
        for number, (name, u_wall, u_roof, u_floor) in BIOCLIMATIC_ZONES.items():
            db.add(ClimateZone(
                id=number, name=name, u_max_wall_em110=u_wall,
                u_max_roof_em110=u_roof, u_max_floor_em110=u_floor,
            ))

    if db.scalar(select(Category).limit(1)) is None:
        cats = {}
        for name, low_carbon in CATEGORIES:
            cats[name] = Category(name=name, is_low_carbon=low_carbon)
            db.add(cats[name])
        db.flush()
        for name, cat, rho, lam, cp, local in MATERIALS:
            db.add(Material(
                name=name, category_id=cats[cat].id, density_kg_m3=rho, conductivity_w_mk=lam,
                specific_heat=cp, is_local=local, source_ref=TYPICAL,
            ))
    db.commit()
