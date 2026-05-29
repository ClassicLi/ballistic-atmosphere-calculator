"""Tests for Reynolds number calculation."""
import numpy as np
from src.reynolds import reynolds_per_m_per_mach


def test_reynolds_sea_level():
    """At sea level: rho=1.225, c=340.3, mu=1.789e-5 → Re/(m·M) ≈ 2.33e7."""
    Re = reynolds_per_m_per_mach(rho=1.225, c=340.3, mu=1.789e-5)
    expected = 1.225 * 340.3 / 1.789e-5
    assert abs(Re - expected) < 1.0


def test_reynolds_array():
    """Should handle arrays."""
    rho = np.array([1.225, 0.736, 0.088])
    c = np.array([340.3, 320.5, 295.1])
    mu = np.array([1.789e-5, 1.63e-5, 1.42e-5])
    Re = reynolds_per_m_per_mach(rho, c, mu)
    assert len(Re) == 3
    assert np.all(Re > 0)


def test_reynolds_zero_viscosity():
    """Should handle zero viscosity gracefully."""
    Re = reynolds_per_m_per_mach(1.0, 300.0, 0.0)
    assert Re == 0.0
