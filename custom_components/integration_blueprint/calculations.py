"""Calculation functions for MVHR energy losses."""

import numpy as np


def calculate_heat_loss(
        t_in: float,
        rh_in: float,
        t_out: float,
        rh_out: float,
        flow_rate_m3h: float
        ) -> float:
    """Calculate heat loss of MVHR system."""
    # Constants
    P_atm = 101325.0  # Pa
    R_da = 287.058    # J/(kg·K)
    Rv = 461.5        # J/(kg·K)

    # Helper to calc Saturation Vapor Pressure (Tetens Equation)
    def get_psat(temp_c: float) -> float:
        # Result in Pa
        return 610.78 * np.exp((17.27 * temp_c) / (temp_c + 237.3))

    # 1. Calculate Properties for INSIDE Air
    psat_in = get_psat(t_in)
    pv_in = rh_in * psat_in
    # Humidity Ratio (W) - kg_water / kg_dry_air
    w_in = 0.622 * pv_in / (P_atm - pv_in)

    # Density of Inside Air
    p_dry_in = P_atm - pv_in
    rho_in = (p_dry_in / (R_da * (t_in + 273.15))) + (pv_in / (Rv * (t_in + 273.15)))

    # Enthalpy Inside (J/kg_da)
    # Note: Enthalpy is usually per unit mass of DRY air.
    h_in = 1006.0 * t_in + w_in * (2501000.0 + 1860.0 * t_in)

    # 2. Calculate Properties for OUTSIDE Air
    psat_out = get_psat(t_out)
    pv_out = rh_out * psat_out
    w_out = 0.622 * pv_out / (P_atm - pv_out)

    # Enthalpy Outside (J/kg_da)
    h_out = 1006.0 * t_out + w_out * (2501000.0 + 1860.0 * t_out)

    # 3. Calculate Mass Flow Rate of DRY AIR

    flow_rate_m3s = flow_rate_m3h / 3600.0
    m_dot_total = flow_rate_m3s * rho_in
    m_dot_da = m_dot_total / (1 + w_in)

    # 4. Calculate Heat Loss
    q_loss = m_dot_da * (h_in - h_out)
    """
    return {
        "rho_in": round(rho_in, 3),
        "w_in": round(w_in, 4),
        "w_out": round(w_out, 4),
        "q_loss": round(q_loss, 0)
    }
    """
    return round(q_loss)
