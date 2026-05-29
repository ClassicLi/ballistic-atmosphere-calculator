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


def test_extended_atmosphere_values():
    """Verify table interpolation in the 86-120 km region."""
    atm = Atmosphere()

    # At 86 km: should be near the mesopause conditions
    r = atm.compute_parameters_at(86000.0)
    assert abs(r["T_K"] - 186.87) < 2.0, f"T at 86km: {r['T_K']}"
    assert r["P_Pa"] < 1.0, f"P at 86km should be < 1 Pa, got {r['P_Pa']}"

    # At 100 km geometric ≈ 98.5 km geopotential: T interpolates to ~220 K
    r = atm.compute_parameters_at(100000.0)
    assert 215.0 < r["T_K"] < 230.0, f"T at 100km: {r['T_K']}"

    # At 120 km geometric ≈ 117.9 km geopotential: T interpolates to ~342 K
    r = atm.compute_parameters_at(120000.0)
    assert 335.0 < r["T_K"] < 370.0, f"T at 120km: {r['T_K']}"
    # Pressure at 120 km should be ~4e-5 Pa
    assert 1e-6 < r["P_Pa"] < 1e-3, f"P at 120km: {r['P_Pa']}"

    # Temperature should increase in the thermosphere (91+ km)
    r_95 = atm.compute_parameters_at(95000.0)
    r_115 = atm.compute_parameters_at(115000.0)
    assert r_115["T_K"] > r_95["T_K"], "Thermosphere should warm with altitude"


def test_derived_quantities_sea_level():
    """Verify speed of sound and viscosity at sea level."""
    atm = Atmosphere()
    r = atm.compute_parameters_at(0.0)
    # Speed of sound at 288.15 K should be ~340.3 m/s
    assert abs(r["c_ms"] - 340.3) < 1.0, f"c at sea level: {r['c_ms']}"
    # Dynamic viscosity at 288.15 K should be ~1.79e-5
    assert abs(r["mu_kgs"] - 1.79e-5) < 1e-7, f"mu at sea level: {r['mu_kgs']}"
    # Reynolds per meter per Mach should be ~2.33e7
    expected_Re = 1.225 * 340.3 / 1.79e-5
    assert abs(r["Re_per_m_per_M"] - expected_Re) < expected_Re * 0.01


def test_input_validation():
    """Verify input validation raises errors for invalid altitudes."""
    atm = Atmosphere()
    # Negative altitude
    try:
        atm.compute(np.array([-1.0]))
        assert False, "Should have raised ValueError"
    except ValueError:
        pass
    # NaN
    try:
        atm.compute(np.array([float('nan')]))
        assert False, "Should have raised ValueError"
    except ValueError:
        pass
    # Inf
    try:
        atm.compute(np.array([float('inf')]))
        assert False, "Should have raised ValueError"
    except ValueError:
        pass
