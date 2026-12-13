import pytest

from app.thermal import assess, layer_resistance, min_thickness_mm


def test_layer_resistance():
    # 100 mm of mineral wool, λ = 0.035 → R = 2.857
    assert layer_resistance(100, 0.035) == pytest.approx(2.857, abs=1e-3)


def test_adobe_wall_altoandino_fails():
    # 300 mm adobe, λ = 0.95: R = 0.316, RT = 0.06 + 0.316 + 0.11 = 0.486, U = 2.059 > 1.00
    r = assess(300, 0.95, 5, "wall")
    assert r.r_value == pytest.approx(0.316, abs=1e-3)
    assert r.u_value == pytest.approx(2.059, abs=1e-3)
    assert r.u_max == 1.00
    assert r.meets_em110 is False


def test_adobe_wall_mesoandino_passes():
    assert assess(300, 0.95, 4, "wall").meets_em110 is True


def test_roof_surface_resistance_depends_on_zone():
    cold = assess(50, 0.04, 5, "roof")
    warm = assess(50, 0.04, 1, "roof")
    assert (cold.rsi, cold.rse) == (0.09, 0.05)
    assert (warm.rsi, warm.rse) == (0.17, 0.05)


def test_min_thickness_reaches_limit():
    d = min_thickness_mm(0.95, 5, "wall")
    assert assess(d, 0.95, 5, "wall").u_value == pytest.approx(1.00, abs=1e-3)


def test_invalid_inputs():
    with pytest.raises(ValueError):
        assess(0, 0.95, 5, "wall")
    with pytest.raises(ValueError):
        assess(100, 0.95, 10, "wall")


def test_floor_over_open_air():
    # 50 mm of cork board as a raised floor in zone 5: Rsi = Rse = 0.09
    r = assess(50, 0.04, 5, "floor")
    assert (r.rsi, r.rse) == (0.09, 0.09)
    assert r.u_max == 3.26
    assert r.meets_em110 is True
    warm = assess(50, 0.04, 1, "floor")
    assert (warm.rsi, warm.rse, warm.u_max) == (0.17, 0.17, 2.63)
