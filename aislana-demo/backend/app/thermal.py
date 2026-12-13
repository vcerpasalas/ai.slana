"""Thermal formulas. Pure functions with no AI, so every result can be traced."""

from dataclasses import dataclass

from .em110 import BIOCLIMATIC_ZONES, surface_resistances, u_max as em110_u_max


@dataclass
class ThermalResult:
    r_value: float          # m²K/W, material layer only
    rsi: float              # m²K/W
    rse: float              # m²K/W
    r_total: float          # m²K/W
    u_value: float          # W/m²K
    u_max: float            # W/m²K, EM.110 limit for the zone and element
    meets_em110: bool


def layer_resistance(thickness_mm: float, conductivity_w_mk: float) -> float:
    """R = d / λ with d in meters."""
    if thickness_mm <= 0:
        raise ValueError("Thickness must be greater than 0")
    if conductivity_w_mk <= 0:
        raise ValueError("Conductivity must be greater than 0")
    return (thickness_mm / 1000.0) / conductivity_w_mk


def assess(thickness_mm: float, conductivity_w_mk: float, zone_number: int, element: str) -> ThermalResult:
    """Single-layer assessment: U = 1 / (Rsi + R + Rse), checked against EM.110."""
    if zone_number not in BIOCLIMATIC_ZONES:
        raise ValueError(f"Unknown bioclimatic zone: {zone_number}")
    rsi, rse = surface_resistances(element, zone_number)
    r = layer_resistance(thickness_mm, conductivity_w_mk)
    r_total = rsi + r + rse
    u = 1.0 / r_total
    u_max = em110_u_max(zone_number, element)
    return ThermalResult(
        r_value=round(r, 3),
        rsi=rsi,
        rse=rse,
        r_total=round(r_total, 3),
        u_value=round(u, 3),
        u_max=u_max,
        meets_em110=u <= u_max,
    )


def min_thickness_mm(conductivity_w_mk: float, zone_number: int, element: str) -> float:
    """Thickness needed to reach U max: d = λ * (1/U max - Rsi - Rse)."""
    u_max = em110_u_max(zone_number, element)
    rsi, rse = surface_resistances(element, zone_number)
    needed_r = (1.0 / u_max) - rsi - rse
    return round(max(needed_r, 0) * conductivity_w_mk * 1000.0, 1)
