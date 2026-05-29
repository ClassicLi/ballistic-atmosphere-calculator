"""Reynolds number calculations for atmospheric flight.

Re/(m·M) = rho * c / mu

Where:
    rho = air density (kg/m^3)
    c   = speed of sound (m/s)
    mu  = dynamic viscosity (kg/(m·s))
"""
import numpy as np


def reynolds_per_m_per_mach(rho: np.ndarray, c: np.ndarray,
                             mu: np.ndarray) -> np.ndarray:
    """Compute Reynolds number per meter per Mach number.

    Re/(m·M) = rho * c / mu
    """
    rho = np.atleast_1d(np.asarray(rho, dtype=float))
    c = np.atleast_1d(np.asarray(c, dtype=float))
    mu = np.atleast_1d(np.asarray(mu, dtype=float))

    with np.errstate(divide="ignore", invalid="ignore"):
        result = np.where(mu > 0, rho * c / mu, 0.0)

    return result
