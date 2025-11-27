"""
Ramjet Engine Design Calculator
================================

Comprehensive ramjet thermodynamic analysis covering all stations (0-6):
- Station 0: Freestream conditions
- Station 1: Inlet capture
- Station 2: Post external compression (after shock)
- Station 3: Diffuser exit (combustor inlet)
- Station 4: Combustor exit
- Station 5: Nozzle throat
- Station 6: Nozzle exit

This module implements ideal ramjet cycle analysis with real component efficiencies.
"""

import math

# Physical constants
GAMMA = 1.4  # Ratio of specific heats for air
GAMMA_HOT = 1.33  # Ratio of specific heats for combustion products
R_AIR = 287.05  # Gas constant for air (J/kg·K)
CP_AIR = 1005.0  # Specific heat at constant pressure for air (J/kg·K)
CP_HOT = 1148.0  # Specific heat for combustion products (J/kg·K)
G = 9.81  # Gravity (m/s²)

# Standard atmosphere
P_SEA_LEVEL = 101325.0  # Pa
T_SEA_LEVEL = 288.15  # K
RHO_SEA_LEVEL = 1.225  # kg/m³
SCALE_HEIGHT = 8500.0  # m

# Fuel properties (Kerosene/JP-8)
LHV_FUEL = 43.0e6  # Lower heating value (J/kg)
FUEL_DENSITY = 800.0  # kg/m³


class AtmosphericConditions:
    """Calculate atmospheric properties at any altitude."""
    
    def __init__(self, altitude):
        """
        Initialize atmospheric conditions.
        
        Args:
            altitude: Altitude in meters
        """
        self.altitude = altitude
        self.calculate_properties()
    
    def calculate_properties(self):
        """Calculate T, P, ρ, a using standard atmosphere model."""
        h = self.altitude
        
        # Temperature lapse rate model
        if h <= 11000:  # Troposphere
            self.temperature = T_SEA_LEVEL - 0.0065 * h
            self.pressure = P_SEA_LEVEL * (self.temperature / T_SEA_LEVEL) ** 5.256
        elif h <= 25000:  # Lower stratosphere
            self.temperature = 216.65  # Constant in stratosphere
            self.pressure = 22632 * math.exp(-0.0001577 * (h - 11000))
        else:  # Upper stratosphere
            self.temperature = 216.65 + 0.0028 * (h - 25000)
            self.pressure = 2488 * (self.temperature / 216.65) ** -11.388
        
        # Density from ideal gas law
        self.density = self.pressure / (R_AIR * self.temperature)
        
        # Speed of sound
        self.speed_of_sound = math.sqrt(GAMMA * R_AIR * self.temperature)
    
    def get_properties(self):
        """Return atmospheric properties as dict."""
        return {
            'altitude': self.altitude,
            'temperature': self.temperature,
            'pressure': self.pressure,
            'density': self.density,
            'speed_of_sound': self.speed_of_sound
        }


class RamjetStation:
    """Base class for a ramjet engine station."""
    
    def __init__(self, station_number, name):
        self.station = station_number
        self.name = name
        self.T = None  # Static temperature (K)
        self.P = None  # Static pressure (Pa)
        self.Tt = None  # Total temperature (K)
        self.Pt = None  # Total pressure (Pa)
        self.rho = None  # Density (kg/m³)
        self.M = None  # Mach number
        self.V = None  # Velocity (m/s)
        self.A = None  # Area (m²)
    
    def calculate_total_properties(self):
        """Calculate total temperature and pressure from static and Mach."""
        if self.T and self.M is not None:
            self.Tt = self.T * (1 + (GAMMA - 1) / 2 * self.M**2)
        if self.P and self.M is not None:
            self.Pt = self.P * (1 + (GAMMA - 1) / 2 * self.M**2)**(GAMMA / (GAMMA - 1))
    
    def calculate_static_from_total(self, gamma=GAMMA):
        """Calculate static properties from total and Mach."""
        if self.Tt and self.M is not None:
            self.T = self.Tt / (1 + (gamma - 1) / 2 * self.M**2)
        if self.Pt and self.M is not None:
            self.P = self.Pt / (1 + (gamma - 1) / 2 * self.M**2)**(gamma / (gamma - 1))
    
    def calculate_velocity(self):
        """Calculate velocity from Mach and temperature."""
        if self.M is not None and self.T:
            a = math.sqrt(GAMMA * R_AIR * self.T)
            self.V = self.M * a
    
    def calculate_density(self):
        """Calculate density from ideal gas law."""
        if self.P and self.T:
            self.rho = self.P / (R_AIR * self.T)
    
    def get_properties(self):
        """Return all properties as dict."""
        return {
            'station': self.station,
            'name': self.name,
            'M': self.M,
            'T': self.T,
            'P': self.P,
            'Tt': self.Tt,
            'Pt': self.Pt,
            'rho': self.rho,
            'V': self.V,
            'A': self.A
        }


class RamjetCalculator:
    """
    Complete ramjet engine design calculator.
    
    Performs station-by-station analysis from freestream to nozzle exit.
    """
    
    def __init__(self, design_inputs):
        """
        Initialize calculator with design inputs.
        
        Args:
            design_inputs: Dict containing:
                - altitude: Flight altitude (m)
                - mach_number: Flight Mach number
                - thrust_requirement: Required thrust (N)
                - inlet_efficiency: Inlet total pressure recovery
                - diffuser_efficiency: Diffuser efficiency
                - combustor_efficiency: Combustion efficiency
                - nozzle_efficiency: Nozzle efficiency
                - combustor_pressure_loss: Fractional pressure loss in combustor
                - target_combustor_temp: Target combustor exit temperature (K)
                - diffuser_exit_mach: Desired Mach at diffuser exit
        """
        self.inputs = design_inputs
        self.stations = {}
        self.mass_flow_air = None
        self.fuel_flow = None
        self.fuel_air_ratio = None
        self.results = {}
        
        # Extract and set defaults
        self.altitude = design_inputs.get('altitude', 10000)
        self.M0 = design_inputs.get('mach_number', 2.5)
        self.thrust_req = design_inputs.get('thrust_requirement', 5000)
        self.eta_inlet = design_inputs.get('inlet_efficiency', 0.90)
        self.eta_diff = design_inputs.get('diffuser_efficiency', 0.95)
        self.eta_comb = design_inputs.get('combustor_efficiency', 0.98)
        self.eta_nozzle = design_inputs.get('nozzle_efficiency', 0.96)
        self.combustor_pressure_loss = design_inputs.get('combustor_pressure_loss', 0.05)
        self.Tt4_target = design_inputs.get('target_combustor_temp', 2000)
        self.M3 = design_inputs.get('diffuser_exit_mach', 0.25)
        
        # Get atmospheric conditions
        self.atm = AtmosphericConditions(self.altitude)
    
    def calculate_station_0(self):
        """Station 0: Freestream conditions."""
        s0 = RamjetStation(0, "Freestream")
        
        # Static conditions from atmosphere
        s0.T = self.atm.temperature
        s0.P = self.atm.pressure
        s0.rho = self.atm.density
        s0.M = self.M0
        
        # Calculate velocity
        s0.V = self.M0 * self.atm.speed_of_sound
        
        # Calculate total properties
        s0.calculate_total_properties()
        
        self.stations[0] = s0
        return s0
    
    def calculate_station_1_capture_area(self):
        """
        Station 1: Inlet capture.
        Calculate required capture area based on thrust requirement.
        """
        s0 = self.stations[0]
        
        # Initial estimate: use momentum theory
        # F ≈ ṁ * ΔV, estimate ΔV from thrust coefficient
        # For ramjet, typical thrust ≈ 0.5 * ṁ * V0
        estimated_mass_flow = self.thrust_req / (0.5 * s0.V)
        
        # A1 = ṁ / (ρ0 * V0)
        A1 = estimated_mass_flow / (s0.rho * s0.V)
        
        # Set mass flow
        self.mass_flow_air = estimated_mass_flow
        
        # Station 1 has same conditions as station 0 (just defines capture)
        s1 = RamjetStation(1, "Inlet Capture")
        s1.T = s0.T
        s1.P = s0.P
        s1.Tt = s0.Tt
        s1.Pt = s0.Pt
        s1.rho = s0.rho
        s1.M = s0.M
        s1.V = s0.V
        s1.A = A1
        
        self.stations[1] = s1
        return s1
    
    def calculate_station_2_shock(self):
        """
        Station 2: Post external compression (normal shock).
        Apply normal shock relations.
        """
        s1 = self.stations[1]
        s2 = RamjetStation(2, "Post-Shock")
        
        M1 = s1.M
        
        # Normal shock relations
        # Mach number after shock
        M2_squared = (1 + (GAMMA - 1) / 2 * M1**2) / (GAMMA * M1**2 - (GAMMA - 1) / 2)
        s2.M = math.sqrt(M2_squared)
        
        # Static pressure ratio
        P2_P1 = 1 + 2 * GAMMA / (GAMMA + 1) * (M1**2 - 1)
        s2.P = s1.P * P2_P1
        
        # Static temperature ratio
        T2_T1 = P2_P1 * (2 + (GAMMA - 1) * M1**2) / ((GAMMA + 1) * M1**2)
        s2.T = s1.T * T2_T1
        
        # Total pressure (with inlet efficiency)
        # Ideal total pressure ratio
        Pt2_Pt1_ideal = ((GAMMA + 1) * M1**2 / (2 + (GAMMA - 1) * M1**2))**(GAMMA / (GAMMA - 1)) * \
                        ((GAMMA + 1) / (2 * GAMMA * M1**2 - (GAMMA - 1)))**(1 / (GAMMA - 1))
        
        s2.Pt = s1.Pt * Pt2_Pt1_ideal * self.eta_inlet
        
        # Total temperature (constant through shock)
        s2.Tt = s1.Tt
        
        # Calculate density and velocity
        s2.calculate_density()
        s2.calculate_velocity()
        
        # Area from continuity
        s2.A = self.mass_flow_air / (s2.rho * s2.V)
        
        self.stations[2] = s2
        return s2
    
    def calculate_station_3_diffuser(self):
        """
        Station 3: Diffuser exit (combustor inlet).
        Subsonic diffusion to target Mach number.
        """
        s2 = self.stations[2]
        s3 = RamjetStation(3, "Diffuser Exit")
        
        # Set target Mach
        s3.M = self.M3
        
        # Total temperature constant through diffuser (adiabatic)
        s3.Tt = s2.Tt
        
        # Total pressure with diffuser efficiency
        s3.Pt = s2.Pt * self.eta_diff
        
        # Calculate static properties from total
        s3.calculate_static_from_total()
        
        # Calculate density and velocity
        s3.calculate_density()
        s3.calculate_velocity()
        
        # Area from continuity
        s3.A = self.mass_flow_air / (s3.rho * s3.V)
        
        self.stations[3] = s3
        return s3
    
    def calculate_station_4_combustor(self):
        """
        Station 4: Combustor exit.
        Calculate fuel requirements and temperature rise.
        """
        s3 = self.stations[3]
        s4 = RamjetStation(4, "Combustor Exit")
        
        # Energy balance for fuel-air ratio
        # CP_AIR * (Tt4 - Tt3) = f * η_comb * LHV_FUEL
        # where f is fuel-air ratio
        delta_Tt = self.Tt4_target - s3.Tt
        f = (CP_AIR * delta_Tt) / (self.eta_comb * LHV_FUEL - CP_HOT * delta_Tt)
        
        self.fuel_air_ratio = f
        self.fuel_flow = f * self.mass_flow_air
        
        # Total temperature after combustion
        s4.Tt = self.Tt4_target
        
        # Total pressure with combustor losses
        s4.Pt = s3.Pt * (1 - self.combustor_pressure_loss)
        
        # Assume combustor is constant area, solve for exit Mach
        # Using Rayleigh flow approximation or assume M4 ≈ M3
        s4.M = self.M3  # Simplified assumption
        
        # Calculate static properties (use hot gas properties)
        # For simplicity, use same gamma (more accurate would use GAMMA_HOT)
        s4.T = s4.Tt / (1 + (GAMMA - 1) / 2 * s4.M**2)
        s4.P = s4.Pt / (1 + (GAMMA - 1) / 2 * s4.M**2)**(GAMMA / (GAMMA - 1))
        
        # Density (with hot gas constant)
        s4.rho = s4.P / (R_AIR * s4.T)
        
        # Velocity
        s4.calculate_velocity()
        
        # Mass flow now includes fuel
        total_mass_flow = self.mass_flow_air + self.fuel_flow
        
        # Area (approximately same as combustor inlet for constant area combustor)
        s4.A = s3.A
        
        self.stations[4] = s4
        self.total_mass_flow = total_mass_flow
        return s4
    
    def calculate_station_5_throat(self):
        """
        Station 5: Nozzle throat.
        Calculate throat area assuming choked flow (M=1).
        """
        s4 = self.stations[4]
        s5 = RamjetStation(5, "Nozzle Throat")
        
        # Throat is choked
        s5.M = 1.0
        
        # Total properties same as station 4 (isentropic nozzle)
        s5.Tt = s4.Tt
        s5.Pt = s4.Pt * self.eta_nozzle
        
        # Static properties at M=1
        s5.T = s5.Tt / (1 + (GAMMA - 1) / 2)
        s5.P = s5.Pt / (1 + (GAMMA - 1) / 2)**(GAMMA / (GAMMA - 1))
        
        # Density
        s5.rho = s5.P / (R_AIR * s5.T)
        
        # Velocity (sonic)
        a5 = math.sqrt(GAMMA * R_AIR * s5.T)
        s5.V = a5
        
        # Throat area from choked mass flow equation
        # ṁ = ρ * A * V = Pt * A / sqrt(Tt) * sqrt(γ/R) * (2/(γ+1))^((γ+1)/(2(γ-1)))
        # A5 = ṁ * sqrt(Tt) / (Pt * sqrt(γ/R) * factor)
        factor = math.sqrt(GAMMA / R_AIR) * ((GAMMA + 1) / 2)**((GAMMA + 1) / (2 * (GAMMA - 1)))
        s5.A = self.total_mass_flow * math.sqrt(s5.Tt) / (s5.Pt * factor)
        
        self.stations[5] = s5
        return s5
    
    def calculate_station_6_exit(self):
        """
        Station 6: Nozzle exit.
        Calculate exit conditions for ideally expanded nozzle.
        """
        s5 = self.stations[5]
        s6 = RamjetStation(6, "Nozzle Exit")
        
        # Exit pressure matches ambient (ideally expanded)
        s6.P = self.atm.pressure
        
        # Total properties (isentropic expansion)
        s6.Tt = s5.Tt
        s6.Pt = s5.Pt
        
        # Calculate exit Mach from pressure ratio
        # P6/Pt6 = (1 + (γ-1)/2 * M6²)^(-γ/(γ-1))
        pressure_ratio = s6.P / s6.Pt
        M6_squared = 2 / (GAMMA - 1) * (pressure_ratio**(-(GAMMA - 1) / GAMMA) - 1)
        s6.M = math.sqrt(M6_squared)
        
        # Static temperature
        s6.T = s6.Tt / (1 + (GAMMA - 1) / 2 * s6.M**2)
        
        # Density
        s6.rho = s6.P / (R_AIR * s6.T)
        
        # Velocity
        s6.calculate_velocity()
        
        # Exit area from area ratio
        # A6/A5 = (1/M6) * ((2/(γ+1)) * (1 + (γ-1)/2 * M6²))^((γ+1)/(2(γ-1)))
        area_ratio = (1 / s6.M) * ((2 / (GAMMA + 1)) * (1 + (GAMMA - 1) / 2 * s6.M**2))**((GAMMA + 1) / (2 * (GAMMA - 1)))
        s6.A = s5.A * area_ratio
        
        self.stations[6] = s6
        return s6
    
    def calculate_thrust(self):
        """Calculate thrust and performance metrics."""
        s0 = self.stations[0]
        s6 = self.stations[6]
        
        # Momentum thrust
        momentum_in = self.mass_flow_air * s0.V
        momentum_out = self.total_mass_flow * s6.V
        thrust_momentum = momentum_out - momentum_in
        
        # Pressure thrust
        thrust_pressure = (s6.P - s0.P) * s6.A
        
        # Net thrust
        thrust_net = thrust_momentum + thrust_pressure
        
        # Specific impulse
        if self.fuel_flow > 0:
            Isp = thrust_net / (self.fuel_flow * G)
        else:
            Isp = 0
        
        # TSFC (Thrust Specific Fuel Consumption) in kg/(N·hr)
        if thrust_net > 0:
            TSFC = (self.fuel_flow * 3600) / thrust_net
        else:
            TSFC = float('inf')
        
        # Thermal efficiency
        kinetic_power_out = 0.5 * self.total_mass_flow * s6.V**2
        kinetic_power_in = 0.5 * self.mass_flow_air * s0.V**2
        fuel_power = self.fuel_flow * LHV_FUEL
        if fuel_power > 0:
            eta_thermal = (kinetic_power_out - kinetic_power_in) / fuel_power
        else:
            eta_thermal = 0
        
        # Propulsive efficiency
        if s6.V + s0.V > 0:
            eta_propulsive = 2 / (1 + s6.V / s0.V)
        else:
            eta_propulsive = 0
        
        # Overall efficiency
        eta_overall = eta_thermal * eta_propulsive
        
        return {
            'thrust_momentum': thrust_momentum,
            'thrust_pressure': thrust_pressure,
            'thrust_net': thrust_net,
            'specific_impulse': Isp,
            'TSFC': TSFC,
            'thermal_efficiency': eta_thermal,
            'propulsive_efficiency': eta_propulsive,
            'overall_efficiency': eta_overall,
            'mass_flow_air': self.mass_flow_air,
            'fuel_flow': self.fuel_flow,
            'fuel_air_ratio': self.fuel_air_ratio,
            'equivalence_ratio': self.calculate_equivalence_ratio()
        }
    
    def calculate_equivalence_ratio(self):
        """Calculate equivalence ratio (φ)."""
        # Stoichiometric fuel-air ratio for kerosene ≈ 0.068
        f_stoich = 0.068
        if f_stoich > 0:
            phi = self.fuel_air_ratio / f_stoich
        else:
            phi = 0
        return phi
    
    def run_complete_analysis(self):
        """Run complete station-by-station analysis."""
        # Station 0: Freestream
        self.calculate_station_0()
        
        # Station 1: Capture area
        self.calculate_station_1_capture_area()
        
        # Station 2: Shock compression
        self.calculate_station_2_shock()
        
        # Station 3: Diffuser
        self.calculate_station_3_diffuser()
        
        # Station 4: Combustor
        self.calculate_station_4_combustor()
        
        # Station 5: Throat
        self.calculate_station_5_throat()
        
        # Station 6: Exit
        self.calculate_station_6_exit()
        
        # Performance calculations
        performance = self.calculate_thrust()
        
        # Compile results
        self.results = {
            'atmospheric': self.atm.get_properties(),
            'stations': {i: self.stations[i].get_properties() for i in self.stations},
            'performance': performance,
            'inputs': self.inputs
        }
        
        return self.results
    
    def get_summary(self):
        """Get human-readable summary of results."""
        if not self.results:
            return "No results available. Run analysis first."
        
        perf = self.results['performance']
        
        summary = f"""
RAMJET ENGINE DESIGN SUMMARY
============================

Flight Conditions:
  Altitude: {self.altitude:.0f} m
  Mach Number: {self.M0:.2f}
  Ambient T: {self.atm.temperature:.1f} K, P: {self.atm.pressure/1000:.2f} kPa

Mass Flow:
  Air: {perf['mass_flow_air']:.3f} kg/s
  Fuel: {perf['fuel_flow']:.4f} kg/s
  Fuel-Air Ratio: {perf['fuel_air_ratio']:.4f}
  Equivalence Ratio: {perf['equivalence_ratio']:.3f}

Thrust:
  Net Thrust: {perf['thrust_net']:.1f} N
  Momentum Component: {perf['thrust_momentum']:.1f} N
  Pressure Component: {perf['thrust_pressure']:.1f} N

Performance:
  Specific Impulse: {perf['specific_impulse']:.1f} s
  TSFC: {perf['TSFC']:.4f} kg/(N·hr)
  Thermal Efficiency: {perf['thermal_efficiency']*100:.1f}%
  Propulsive Efficiency: {perf['propulsive_efficiency']*100:.1f}%
  Overall Efficiency: {perf['overall_efficiency']*100:.1f}%

Station Summary:
  Inlet Capture Area (A1): {self.stations[1].A*10000:.2f} cm²
  Diffuser Exit Area (A3): {self.stations[3].A*10000:.2f} cm²
  Throat Area (A5): {self.stations[5].A*10000:.2f} cm²
  Exit Area (A6): {self.stations[6].A*10000:.2f} cm²
  Exit Mach: {self.stations[6].M:.2f}
  Exit Velocity: {self.stations[6].V:.1f} m/s
"""
        return summary


def validate_calculator():
    """Run validation test with typical ramjet parameters."""
    print("Running Ramjet Calculator Validation Test...")
    print("=" * 60)
    
    # Typical ramjet design point
    design = {
        'altitude': 10000,  # 10 km
        'mach_number': 2.5,
        'thrust_requirement': 5000,  # 5 kN
        'inlet_efficiency': 0.90,
        'diffuser_efficiency': 0.95,
        'combustor_efficiency': 0.98,
        'nozzle_efficiency': 0.96,
        'combustor_pressure_loss': 0.05,
        'target_combustor_temp': 2000,  # K
        'diffuser_exit_mach': 0.25
    }
    
    calc = RamjetCalculator(design)
    results = calc.run_complete_analysis()
    
    print(calc.get_summary())
    
    print("\nDetailed Station Data:")
    print("-" * 60)
    for i in sorted(calc.stations.keys()):
        station = calc.stations[i]
        print(f"\nStation {i}: {station.name}")
        print(f"  M = {station.M:.3f}")
        print(f"  T = {station.T:.1f} K, P = {station.P/1000:.2f} kPa")
        print(f"  Tt = {station.Tt:.1f} K, Pt = {station.Pt/1000:.2f} kPa")
        if station.A:
            print(f"  A = {station.A*10000:.2f} cm²")
        if station.V:
            print(f"  V = {station.V:.1f} m/s")
    
    print("\n" + "=" * 60)
    print("Validation complete!")
    
    return results


if __name__ == "__main__":
    # Run validation when module is executed directly
    validate_calculator()

