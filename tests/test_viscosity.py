"""Tests for viscosity calculation."""
import numpy as np
from src.viscosity import sutherland_viscosity


def test_sutherland_sea_level():
    """At 288.15 K, viscosity should be ~1.789e-5 kg/(m·s)."""
    mu = sutherland_viscosity(288.15)
    assert abs(mu - 1.789e-5) < 1e-7


def test_sutherland_cold():
    """At 216.65 K (tropopause), viscosity should be ~1.42e-5."""
    mu = sutherland_viscosity(216.65)
    assert 1.4e-5 < mu < 1.5e-5


def test_sutherland_hot():
    """At 360 K (thermosphere), viscosity should increase."""
    mu = sutherland_viscosity(360.0)
    assert 1.9e-5 < mu < 2.5e-5


def test_sutherland_vectorized():
    """Should handle numpy arrays."""
    T = np.array([200.0, 250.0, 300.0, 350.0])
    mu = sutherland_viscosity(T)
    assert len(mu) == 4
    assert np.all(mu > 0)


def test_sutherland_monotonic():
    """Viscosity should increase monotonically with temperature."""
    T = np.linspace(100, 500, 100)
    mu = sutherland_viscosity(T)
    assert np.all(np.diff(mu) > 0)
