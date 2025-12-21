def calculate_heat_loss(t_in, rh_in, t_out, rh_out, flow_rate_m3h):
    # Constants
    P_atm = 101325.0  # Pa
    R_da = 287.058    # J/(kg·K)
    Rv = 461.5        # J/(kg·K)
    cp_da = 1006.0    # J/(kg·K)
    cp_v = 1860.0     # J/(kg·K)
    h_fg = 2501000.0  # J/kg (approximate at 0C, or we can use 2501 - 2.361*T formula for kJ/kg)
    # Let's use the specific enthalpy formula: h = 1.006*T + W*(2501 + 1.86*T) in kJ/kg
    # Converting to J/kg: h = 1006*T + W*(2501000 + 1860*T)
    
    # Helper to calc Saturation Vapor Pressure (Tetens Equation)
    def get_psat(temp_c):
        # Result in Pa
        return 610.78 * np.exp((17.27 * temp_c) / (temp_c + 237.3))

    # 1. Calculate Properties for INSIDE Air
    psat_in = get_psat(t_in)
    pv_in = rh_in * psat_in
    # Humidity Ratio (W) - kg_water / kg_dry_air
    # W = 0.622 * pv / (Patm - pv)
    w_in = 0.622 * pv_in / (P_atm - pv_in)
    
    # Density of Inside Air (assuming the 180m3/h is measuring the displaced inside air)
    # rho_moist = (Patm) / (Ra * T) * (1+W)/(1+1.6078W) ... actually easier:
    # rho = (P_atm - pv_in)/(R_da * (t_in + 273.15)) + pv_in/(Rv * (t_in + 273.15))
    # Alternatively: v_moist = (Ra * T / P_da) * (1 + 1.6078 * W) ... no let's use the density of moist air directly
    # Volume is total volume.
    # rho_moist = (mass_da + mass_v) / Volume
    # Density = (P_atm) / (R_da * T * (1 + 1.6078 * W)) * (1 + W) ? No.
    # Standard formula: Density = (P_dry / (R_da * T)) + (P_v / (Rv * T))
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
    # We assume the ventilation rate 180 m^3/h is the volume of the inside air leaving.
    # Mass flow dry air = Volumetric Flow * Density_moist * (1 / (1 + w_in)) 
    # Wait, Density_moist is m_total / V_total. 
    # m_total_dot = V_dot * rho_in
    # m_da_dot = m_total_dot / (1 + w_in)
    
    flow_rate_m3s = flow_rate_m3h / 3600.0
    m_dot_total = flow_rate_m3s * rho_in
    m_dot_da = m_dot_total / (1 + w_in)

    # 4. Calculate Heat Loss
    # Q = m_dot_da * (h_in - h_out)
    q_loss = m_dot_da * (h_in - h_out)
    '''
    return {
        "rho_in": round(rho_in, 3),
        "w_in": round(w_in, 4),
        "w_out": round(w_out, 4),
        "q_loss": round(q_loss, 0)
    }
    '''
    return round(q_loss)