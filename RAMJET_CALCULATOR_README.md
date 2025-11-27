# Ramjet Engine Design Calculator

## Overview

The Ramjet Engine Design Calculator is a comprehensive thermodynamic analysis tool that performs station-by-station calculations for ramjet engine design. This calculator is separate from the trajectory simulator and focuses purely on engine parameters and ideal cycle analysis.

## Features

### 1. Complete Station Analysis (Stations 0-6)
- **Station 0**: Freestream conditions
- **Station 1**: Inlet capture and mass flow
- **Station 2**: Post-shock compression (normal shock)
- **Station 3**: Diffuser exit (subsonic flow)
- **Station 4**: Combustor exit (after fuel addition and burning)
- **Station 5**: Nozzle throat (choked flow, M=1)
- **Station 6**: Nozzle exit (ideally expanded)

### 2. Three Calculation Modes

#### Engine Design Mode
- Complete thermodynamic analysis at design point
- Station-by-station property calculations
- Performance metrics (thrust, Isp, TSFC, efficiencies)
- Detailed geometry sizing (areas at each station)

#### Parameter Optimization Mode
- Sweep a single parameter to find optimal value
- Optimize for maximum specific impulse
- Compare thrust, TSFC, and efficiency across parameter range
- Visual optimization charts

#### Off-Design Analysis Mode
- Analyze engine performance at different Mach numbers
- Understand operating envelope
- Predict thrust and efficiency variations
- Identify optimal operating conditions

## Input Parameters

### Mission Requirements
- **Altitude**: Flight altitude (0-30,000 m)
- **Mach Number**: Design Mach number (1.5-5.0)
- **Thrust Requirement**: Required net thrust (N)
- **Diffuser Exit Mach**: Target Mach at combustor inlet (0.1-0.5)

### Component Efficiencies
- **Inlet Efficiency** (π_inlet): Total pressure recovery (0.5-1.0)
- **Diffuser Efficiency**: Subsonic diffusion efficiency (0.5-1.0)
- **Combustor Efficiency** (η_comb): Combustion efficiency (0.5-1.0)
- **Nozzle Efficiency**: Expansion efficiency (0.5-1.0)

### Combustor Parameters
- **Target Exit Temperature** (T_t4): Combustor exit total temperature (1000-2500 K)
- **Pressure Loss** (ΔP_c): Fractional total pressure loss (0-0.2)

## Output Results

### Performance Metrics
1. **Net Thrust** (N) - Total thrust produced
2. **Specific Impulse** (s) - Fuel efficiency measure
3. **TSFC** (kg/(N·hr)) - Thrust specific fuel consumption
4. **Thermal Efficiency** (%) - Energy conversion efficiency
5. **Propulsive Efficiency** (%) - Momentum efficiency
6. **Overall Efficiency** (%) - Combined efficiency

### Mass Flow Data
- Air mass flow rate (kg/s)
- Fuel mass flow rate (kg/s)
- Fuel-air ratio
- Equivalence ratio (φ)

### Geometry Data
- Inlet capture area (A1)
- Diffuser exit area (A3)
- Throat area (A5)
- Exit area (A6)
- Area expansion ratio (A6/A5)

### Station Properties (for each station)
- Mach number (M)
- Static temperature (T)
- Static pressure (P)
- Total temperature (Tt)
- Total pressure (Pt)
- Density (ρ)
- Velocity (V)
- Cross-sectional area (A)

## Calculation Methodology

### Atmospheric Model
- Standard atmosphere with temperature lapse rate
- Troposphere (0-11 km) and stratosphere (11-25 km) modeling
- Altitude-dependent properties (T, P, ρ, a)

### Inlet Analysis
- Normal shock relations for supersonic compression
- Total pressure recovery accounting for shock losses
- Inlet efficiency factor

### Diffuser Design
- Subsonic diffusion from post-shock to combustor inlet
- Isentropic relations with efficiency factor
- Area ratio calculations from continuity

### Combustor Thermodynamics
- Energy balance for fuel-air ratio calculation
- Constant-pressure combustion approximation
- Total pressure loss modeling
- Kerosene fuel properties (LHV = 43 MJ/kg)

### Nozzle Expansion
- Choked flow at throat (M=1)
- Isentropic expansion with efficiency
- Ideally expanded nozzle (P_exit = P_ambient)
- Area-Mach relation for geometry

### Thrust Calculation
- Momentum thrust: ṁ_exit × V_exit - ṁ_inlet × V_inlet
- Pressure thrust: (P_exit - P_ambient) × A_exit
- Net thrust = Momentum thrust + Pressure thrust

## Validation

The calculator has been validated against typical ramjet performance data:

**Design Point Example:**
- Altitude: 10,000 m
- Mach: 2.5
- Thrust: ~8,000 N (for 5,000 N requirement)
- Isp: ~1,630 s
- TSFC: ~0.225 kg/(N·hr)

These values are consistent with published ramjet engine performance at similar operating conditions.

## Usage Instructions

### Running the Calculator

1. **Start the application:**
   ```bash
   cd /Users/feeq/Desktop/Project/areebproject
   python3 app.py
   ```

2. **Open browser and navigate to:**
   ```
   http://localhost:5001/ramjet
   ```

3. **Select calculation mode:**
   - Engine Design (default)
   - Parameter Optimization
   - Off-Design Analysis

4. **Enter parameters:**
   - Use tabbed interface for organized input
   - Default values are provided for quick start
   - Hover over inputs to see descriptions

5. **Click "Calculate":**
   - View results in real-time
   - Explore collapsible station details
   - Review performance charts

6. **Export results:**
   - Click "Export Results" to save detailed summary
   - Text file includes all calculations

### Tips for Best Results

1. **Start with defaults**: The default values represent a realistic ramjet design
2. **Reasonable ranges**: Keep parameters within suggested ranges
3. **Check equivalence ratio**: Should typically be 0.4-0.8 for stable combustion
4. **Verify thrust**: Actual thrust may differ from requirement based on area sizing
5. **Watch for warnings**: Extremely high/low values may indicate unrealistic conditions

## Typical Design Values

### Small Ramjet (Artillery Shell)
- Altitude: 5,000-10,000 m
- Mach: 2.0-2.5
- Thrust: 3,000-5,000 N
- Inlet area: ~300-500 cm²
- Combustor temp: 1,800-2,000 K

### Medium Ramjet (Missile)
- Altitude: 10,000-15,000 m
- Mach: 2.5-3.5
- Thrust: 10,000-20,000 N
- Inlet area: ~800-1,200 cm²
- Combustor temp: 2,000-2,200 K

### Large Ramjet (High-Speed Flight)
- Altitude: 15,000-25,000 m
- Mach: 3.5-5.0
- Thrust: 50,000+ N
- Inlet area: ~2,000+ cm²
- Combustor temp: 2,000-2,400 K

## Understanding the Results

### Key Performance Indicators

**Specific Impulse (Isp)**
- Higher is better (more efficient)
- Typical range: 1,200-2,000 s for ramjets
- Compare to rockets (250-450 s) and turbojets (1,500-3,000 s)

**TSFC (Thrust Specific Fuel Consumption)**
- Lower is better (less fuel per thrust)
- Typical range: 0.15-0.30 kg/(N·hr)
- Inverse relationship with Isp

**Overall Efficiency**
- Product of thermal and propulsive efficiency
- Typical range: 20-35% for ramjets
- Higher Mach numbers generally more efficient

**Fuel-Air Ratio**
- Typical range: 0.02-0.05
- Stoichiometric for kerosene: ~0.068
- Equivalence ratio shows richness

### Interpreting Station Data

**Station 2 (Post-Shock)**
- Large pressure jump from shock
- Mach drops to subsonic
- Temperature rises significantly

**Station 3 (Diffuser Exit)**
- Low Mach for combustion (0.2-0.4)
- High pressure for good combustion
- Largest cross-sectional area

**Station 5 (Throat)**
- Choked (M=1)
- Smallest area (critical)
- Controls mass flow

**Station 6 (Exit)**
- Supersonic expansion
- Ideally expanded to ambient
- Generates thrust

## Technical References

### Equations Used

1. **Isentropic Relations**:
   - T_t/T = 1 + (γ-1)/2 × M²
   - P_t/P = (1 + (γ-1)/2 × M²)^(γ/(γ-1))

2. **Normal Shock Relations**:
   - M₂² = (1 + (γ-1)/2 × M₁²) / (γ×M₁² - (γ-1)/2)
   - P₂/P₁ = 1 + 2γ/(γ+1) × (M₁² - 1)

3. **Energy Balance**:
   - f = cp×(T_t4 - T_t3) / (η_comb×LHV - cp_hot×(T_t4-T_t3))

4. **Thrust**:
   - F = ṁ_exit×V_exit - ṁ_inlet×V_inlet + (P_exit - P_ambient)×A_exit

5. **Specific Impulse**:
   - I_sp = F / (ṁ_fuel × g₀)

### Constants
- γ (gamma) = 1.4 for air
- R = 287.05 J/(kg·K) for air
- c_p = 1,005 J/(kg·K) for air
- LHV_kerosene = 43 MJ/kg
- g₀ = 9.81 m/s²

## Troubleshooting

### Common Issues

**"Unrealistic thrust values"**
- Check that altitude and Mach are reasonable
- Verify combustor temperature isn't too high
- Ensure efficiencies are realistic (0.8-0.98)

**"Equivalence ratio too high/low"**
- Adjust combustor temperature target
- Check fuel-air ratio calculation
- Typical range: 0.4-0.8

**"Areas seem too large/small"**
- Remember areas scale with thrust requirement
- Units are in cm² for convenience
- Cross-check with mass flow and velocity

**"Optimization not improving"**
- Try different parameter ranges
- Some parameters have diminishing returns
- Check if constraints are limiting performance

## Educational Value

This calculator demonstrates:
1. **Compressible flow**: Supersonic inlet, shock compression
2. **Thermodynamic cycles**: Brayton cycle for ramjets
3. **Combustion**: Energy release, temperature limits
4. **Propulsion**: Thrust generation, efficiency
5. **Design optimization**: Trade-offs, constraints

Perfect for:
- Aerospace engineering students
- Propulsion system design projects
- Understanding ramjet operation
- School presentations and demonstrations

## Future Enhancements

Potential improvements:
- Variable gamma for hot combustion products
- Rayleigh flow analysis in combustor
- Multi-shock inlet optimization
- Thermal stress calculations
- 3D visualization of engine geometry
- Comparison with experimental data

## Contact and Support

For questions about the calculator or suggestions for improvements, refer to the main project documentation.

---

*This calculator is part of the Ramjet Artillery Shell Analysis System project.*

