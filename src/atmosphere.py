"""1976 U.S. Standard Atmosphere model calculation engine.

Supports geometric altitudes from 0 to 120+ km. Uses the 8-layer model
for 0-86 km and table interpolation for 86-120 km.

Reference: NOAA/NASA/USAF U.S. Standard Atmosphere, 1976.
"""
import json
import os
from typing import Dict, List, Any

import numpy as np
from scipy.interpolate import interp1d


class Atmosphere:
    """1976 U.S. Standard Atmosphere calculator."""

    def __init__(self, config_path: str = None):
        """Load atmosphere configuration.

        Args:
            config_path: Path to atmosphere_1976.json. If None, uses default
                         relative to this file.
        """
        if config_path is None:
            config_path = os.path.join(
                os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                "resources", "atmosphere_1976.json"
            )
        with open(config_path, "r") as f:
            config = json.load(f)

        self._load_constants(config["constants"])
        self._load_layers(config["layers"])
        self._load_extended(config["extended"])

    def _load_constants(self, c: Dict[str, float]):
        """Load physical constants."""
        self.T0 = c["T0"]
        self.P0 = c["P0"]
        self.rho0 = c["rho0"]
        self.g0 = c["g0"]
        self.M0 = c["M0"]
        self.R_star = c["R_star"]
        self.gamma = c["gamma"]
        self.r0 = c["r0"]
        # Sutherland constants
        self.C1 = c["C1"]
        self.S = c["S"]
        # Speed of sound coefficient: sqrt(gamma * R_star / M0)
        self._c_coeff = np.sqrt(self.gamma * self.R_star / self.M0)
        # Pre-compute exponent coefficient: g0 * M0 / R_star
        self._exp_coeff = self.g0 * self.M0 / self.R_star

    def _load_layers(self, layers: List[Dict[str, float]]):
        """Load atmospheric layer definitions."""
        self.layers = []
        for i, layer in enumerate(layers):
            self.layers.append({
                "h_base": layer["h_base"],
                "T_base": layer["T_base"],
                "L": layer["L"],
                "layer_idx": i,
            })

        # Compute base pressures for each layer
        self._compute_layer_base_pressures()

    def _compute_layer_base_pressures(self):
        """Pre-compute base pressure at each layer boundary."""
        self.layers[0]["P_base"] = self.P0

        for i in range(1, len(self.layers)):
            prev = self.layers[i - 1]
            curr = self.layers[i]
            h_prev = prev["h_base"]
            h_curr = curr["h_base"]
            T_prev_base = prev["T_base"]
            L = prev["L"]
            P_prev_base = prev["P_base"]

            if L == 0.0:
                P_base = P_prev_base * np.exp(
                    -self._exp_coeff * (h_curr - h_prev) / T_prev_base
                )
            else:
                T_at_boundary = T_prev_base + L * (h_curr - h_prev)
                P_base = P_prev_base * (T_at_boundary / T_prev_base) ** (-self._exp_coeff / L)
            curr["P_base"] = P_base

    def _load_extended(self, ext: Dict[str, Any]):
        """Load extended atmosphere data (86-120 km)."""
        self.ext_h = np.array(ext["h_km"]) * 1000.0
        self.ext_T = np.array(ext["T_K"])
        self.ext_P = np.array(ext["P_Pa"])
        self._T_interp = interp1d(self.ext_h, self.ext_T, kind="linear",
                                   fill_value="extrapolate")
        self._P_interp = interp1d(self.ext_h, np.log(self.ext_P), kind="linear",
                                   fill_value="extrapolate")

    def geometric_to_geopotential(self, z: np.ndarray) -> np.ndarray:
        """Convert geometric altitude (m) to geopotential altitude (m)."""
        return self.r0 * z / (self.r0 + z)

    def compute(self, z_geometric: np.ndarray) -> List[Dict[str, float]]:
        """Compute atmospheric properties at given geometric altitudes.

        Args:
            z_geometric: Array of geometric altitudes in meters.
                         Valid range: 0 to ~120,000 m.
                         Negative values raise ValueError.

        Returns:
            List of dicts with atmospheric properties.

        Raises:
            ValueError: If any altitude is negative or contains NaN/Inf.
        """
        z_geometric = np.atleast_1d(np.asarray(z_geometric, dtype=float))

        # Validate input
        if np.any(z_geometric < 0):
            raise ValueError("Geometric altitude must be >= 0 meters")
        if np.any(~np.isfinite(z_geometric)):
            raise ValueError("Geometric altitude contains NaN or Inf values")

        h = self.geometric_to_geopotential(z_geometric)

        results = []
        for i, (z_geom, h_val) in enumerate(zip(z_geometric, h)):
            T = self._compute_temperature(h_val)
            P = self._compute_pressure(h_val, T)
            rho = self._compute_density(P, T)
            c = self._compute_speed_of_sound(T)
            mu = self._compute_viscosity(T)
            Re_per_m_per_M = rho * c / mu if mu > 0 else 0.0

            results.append({
                "z_geom_m": float(z_geom),
                "z_geop_m": float(h_val),
                "T_K": float(T),
                "P_Pa": float(P),
                "rho_kgm3": float(rho),
                "c_ms": float(c),
                "mu_kgs": float(mu),
                "Re_per_m_per_M": float(Re_per_m_per_M),
            })

        return results

    def _find_layer(self, h_geop: float) -> tuple:
        """Find which atmospheric layer contains the given geopotential altitude."""
        for i in range(len(self.layers) - 1, -1, -1):
            if h_geop >= self.layers[i]["h_base"]:
                return self.layers[i], i
        return self.layers[0], 0

    def _compute_temperature(self, h_geop: float) -> float:
        """Compute temperature at given geopotential altitude."""
        max_layer_h = self.layers[-1]["h_base"]  # 84852 m (last analytical layer base)

        # Transition buffer: use analytical model up to 1000 m above the
        # last layer base (85852 m), since the topmost layer (mesopause)
        # is isothermal at 186.867 K. Beyond that, switch to table
        # interpolation which starts at 86000 m.
        if h_geop <= max_layer_h + 1000:
            layer, idx = self._find_layer(h_geop)
            if layer["L"] == 0.0:
                return layer["T_base"]
            else:
                return layer["T_base"] + layer["L"] * (h_geop - layer["h_base"])
        else:
            return float(self._T_interp(h_geop))

    def _compute_pressure(self, h_geop: float, T: float) -> float:
        """Compute pressure at given geopotential altitude.

        Note: The T parameter is used in the gradient-layer branch only;
        in the isothermal and extended-table branches the computation
        does not depend on the passed-in temperature value.
        """
        max_layer_h = self.layers[-1]["h_base"]  # 84852 m

        # Same transition buffer as _compute_temperature (see above)
        if h_geop <= max_layer_h + 1000:
            layer, idx = self._find_layer(h_geop)
            if layer["L"] == 0.0:
                return layer["P_base"] * np.exp(
                    -self._exp_coeff * (h_geop - layer["h_base"]) / layer["T_base"]
                )
            else:
                T_base = layer["T_base"]
                return layer["P_base"] * (T / T_base) ** (-self._exp_coeff / layer["L"])
        else:
            return float(np.exp(self._P_interp(h_geop)))

    def _compute_density(self, P: float, T: float) -> float:
        """Compute density using ideal gas law."""
        return P * self.M0 / (self.R_star * T)

    def _compute_speed_of_sound(self, T: float) -> float:
        """Compute speed of sound."""
        return self._c_coeff * np.sqrt(T)

    def _compute_viscosity(self, T: float) -> float:
        """Compute dynamic viscosity using Sutherland's law."""
        return self.C1 * T ** 1.5 / (T + self.S)

    def compute_parameters_at(self, z_geometric: float) -> Dict[str, float]:
        """Convenience method for single altitude."""
        results = self.compute(np.array([z_geometric]))
        return results[0]
