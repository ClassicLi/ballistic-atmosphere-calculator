"""Tests for atmosphere calculation engine."""
import numpy as np
from src.atmosphere import Atmosphere


def test_sea_level_values():
    """Verify sea level (0 km geometric) returns standard conditions."""
    atm = Atmosphere()
    results = atm.compute(np.array([0.0]))
    r = results[0]
    assert abs(r["T_K"] - 288.15) < 0.1
    assert abs(r["P_Pa"] - 101325.0) < 1.0
    assert abs(r["rho_kgm3"] - 1.225) < 0.001


def test_tropopause_isothermal():
    """At 11-20 km, temperature should be constant at 216.65 K."""
    atm = Atmosphere()
    results = atm.compute(np.array([11000.0, 15000.0, 20000.0]))
    for r in results:
        assert abs(r["T_K"] - 216.65) < 0.5


def test_layer_continuity():
    """Pressure should be continuous across layer boundaries."""
    atm = Atmosphere()
    eps = 1.0  # 1 meter below boundary
    for h_boundary in [11000.0, 20000.0, 32000.0, 47000.0, 51000.0, 71000.0]:
        results = atm.compute(np.array([h_boundary - eps, h_boundary + eps]))
        p_diff_ratio = abs(results[1]["P_Pa"] - results[0]["P_Pa"]) / results[0]["P_Pa"]
        assert p_diff_ratio < 0.01, f"Layer boundary {h_boundary}m not continuous: ratio={p_diff_ratio}"


def test_temperature_lapse_rate():
    """Verify temperature lapse rate in troposphere (0-11 km)."""
    atm = Atmosphere()
    results = atm.compute(np.array([0.0, 10000.0]))
    T_diff = results[0]["T_K"] - results[1]["T_K"]
    assert 60 < T_diff < 70, f"Expected ~65K drop, got {T_diff}"


def test_batch_computation():
    """Verify batch computation returns correct number of results."""
    atm = Atmosphere()
    heights = np.linspace(0, 120000, 121)  # 0 to 120km every 1km
    results = atm.compute(heights)
    assert len(results) == 121
    assert all("T_K" in r for r in results)
    assert all("P_Pa" in r for r in results)
    assert all("rho_kgm3" in r for r in results)
    assert all("c_ms" in r for r in results)
    assert all("mu_kgs" in r for r in results)
    assert all("Re_per_m_per_M" in r for r in results)


def test_geometric_to_geopotential():
    """Verify geopotential altitude conversion."""
    atm = Atmosphere()
    h_geo = 100000.0  # 100 km geometric
    h_geop = atm.geometric_to_geopotential(h_geo)
    expected = 6356766.0 * 100000.0 / (6356766.0 + 100000.0)
    assert abs(h_geop - expected) < 1.0
    assert h_geop < h_geo
