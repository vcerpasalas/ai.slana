"""Values taken from Peru's RNE Norma EM.110
"Confort térmico y lumínico con eficiencia energética".

Every number here comes from the norm, so the app can show where each one comes from.
Check them against the official PDF before you use the app for a real project.
"""

# Tabla N° 2: maximum thermal transmittance (U max), W/m²K
# zone_number: (official name, u_max_wall, u_max_roof, u_max_floor)
BIOCLIMATIC_ZONES = {
    1: ("Desértico costero", 2.36, 2.21, 2.63),
    2: ("Desértico", 3.20, 2.20, 2.63),
    3: ("Interandino bajo", 2.36, 2.21, 2.63),
    4: ("Mesoandino", 2.36, 2.21, 2.63),
    5: ("Altoandino", 1.00, 0.83, 3.26),
    6: ("Nevado", 0.99, 0.80, 3.26),
    7: ("Ceja de montaña", 2.36, 2.20, 2.63),
    8: ("Subtropical húmedo", 3.60, 2.20, 2.63),
    9: ("Tropical húmedo", 3.60, 2.20, 2.63),
}

ELEMENTS = ("wall", "roof", "floor")


def u_max(zone_number: int, element: str) -> float:
    _, wall, roof, floor = BIOCLIMATIC_ZONES[zone_number]
    return {"wall": wall, "roof": roof, "floor": floor}[element]

# Zones where the norm treats roof heat flow as upward (cold zones)
COLD_ZONES = {4, 5, 6}

SOURCE = "RNE EM.110, Tabla N° 2 and Anexo N° 2"


def surface_resistances(element: str, zone_number: int) -> tuple[float, float]:
    """Return (Rsi, Rse) in m²K/W for a wall or a roof.

    Walls: Anexo N° 2, numeral 3.1 (Rse = 0.11, Rsi = 0.06).
    Roofs: Rse = 0.05 in every zone, Rsi = 0.09 in zones 4, 5 and 6
    and 0.17 in zones 1, 2, 3, 7, 8 and 9.
    Floors over open air (Anexo N° 2, numeral 10): Rsi = Rse = 0.09 in zones 4, 5 and 6
    and 0.17 in the other zones. Floors on the ground follow another method and are not covered.
    """
    if element == "wall":
        return 0.06, 0.11
    if element == "roof":
        rsi = 0.09 if zone_number in COLD_ZONES else 0.17
        return rsi, 0.05
    if element == "floor":
        r = 0.09 if zone_number in COLD_ZONES else 0.17
        return r, r
    raise ValueError(f"Unknown element: {element}")
