"""Dynamic viscosity calculation using Sutherland's law.

Sutherland's formula: mu = C1 * T^(3/2) / (T + S)

Constants:
    C1 = 1.458e-06 kg/(m·s·K^(3/2))
    S  = 110.4 K
"""
import numpy as np

SUTHERLAND_C1 = 1.458e-06
SUTHERLAND_S = 110.4


def sutherland_viscosity(T: np.ndarray) -> np.ndarray:
    """Compute dynamic viscosity of air using Sutherland's law.

    Args:
        T: Absolute temperature in Kelvin, scalar or numpy array.

    Returns:
        Dynamic viscosity in kg/(m·s) [Pa·s].
    """
    T = np.atleast_1d(np.asarray(T, dtype=float))
    return SUTHERLAND_C1 * T ** 1.5 / (T + SUTHERLAND_S)
