"""
Ramjet Artillery Shell Trajectory Simulator - Advanced Edition
===============================================================

This application calculates the trajectory of a ramjet-powered artillery shell
using advanced ballistic equations with environmental effects.

Engineering Concepts:
- Ballistic trajectory with drag (Mach-dependent)
- Ramjet thrust integration
- PKS (Proportional Navigation) guidance for impact prediction
- Performance metrics (specific impulse, fuel efficiency)
- Wind and temperature effects
- Multi-scenario comparison
- Parametric optimization
"""

from flask import Flask, render_template, request, jsonify, send_file
import numpy as np
import math
import json
import io
import csv
from datetime import datetime
from artillery_database import get_artillery_list, get_default_parameters
from ramjet_calculator import RamjetCalculator

app = Flask(__name__)

# Physical constants
G = 9.81  # Gravity (m/s²)
RHO_SEA_LEVEL = 1.225  # Air density at sea level (kg/m³)
SCALE_HEIGHT = 8500  # Atmospheric scale height (m)
GAMMA = 1.4  # Ratio of specific heats for air
R_AIR = 287.05  # Gas constant for air (J/kg·K)
T_SEA_LEVEL = 288.15  # Standard sea level temperature (K)


class RamjetArtilleryShell:
    """
    Simulates a ramjet-powered artillery shell trajectory with advanced physics.
    
    This class handles:
    1. Shell ballistics (mass, diameter, Mach-dependent drag)
    2. Ramjet propulsion (thrust, fuel consumption)
    3. Environmental effects (wind, temperature)
    4. Trajectory calculation with Mach number tracking
    5. Target guidance and impact prediction
    """
    
    def __init__(self, shell_params, ramjet_params, target_params, env_params=None):
        # Shell parameters
        self.mass_dry = shell_params['mass']  # kg (shell without fuel)
        self.diameter = shell_params['diameter']  # m
        self.v0 = shell_params['muzzle_velocity']  # m/s
        self.launch_angle = shell_params['launch_angle']  # degrees
        
        # Ramjet parameters
        self.thrust = ramjet_params['thrust']  # Newtons
        self.burn_time = ramjet_params['burn_time']  # seconds
        self.fuel_mass = ramjet_params['fuel_mass']  # kg
        self.specific_impulse = ramjet_params['specific_impulse']  # seconds
        
        # Target parameters
        self.target_distance = target_params['distance']  # m
        self.target_elevation = target_params['elevation']  # m
        
        # Environmental parameters (with defaults)
        if env_params is None:
            env_params = {}
        self.wind_speed = env_params.get('wind_speed', 0)  # m/s
        self.wind_direction = env_params.get('wind_direction', 90)  # degrees (90 = perpendicular)
        self.temperature = env_params.get('temperature', 15)  # Celsius
        
        # Calculated parameters
        self.cross_section = math.pi * (self.diameter / 2) ** 2  # m²
        self.base_drag_coefficient = 0.3  # Base C_d for subsonic
        self.initial_mass = self.mass_dry + self.fuel_mass
        
        # Convert wind to components (assume wind in horizontal plane)
        wind_rad = math.radians(self.wind_direction)
        self.wind_x = self.wind_speed * math.cos(wind_rad)
        self.wind_y = 0  # Wind typically horizontal
        
        # Temperature in Kelvin
        self.temp_kelvin = self.temperature + 273.15
        
    def air_density(self, altitude):
        """
        Calculate air density at given altitude with temperature correction.
        
        ρ(h) = ρ₀ * (T₀/T) * e^(-h/H)
        Accounts for both altitude and temperature effects
        """
        temp_ratio = T_SEA_LEVEL / self.temp_kelvin
        return RHO_SEA_LEVEL * temp_ratio * math.exp(-altitude / SCALE_HEIGHT)
    
    def speed_of_sound(self, altitude):
        """
        Calculate speed of sound at altitude.
        
        a = √(γ * R * T)
        Temperature decreases with altitude: T = T₀ - 0.0065*h
        """
        temp_at_altitude = self.temp_kelvin - 0.0065 * altitude
        if temp_at_altitude < 216.65:  # Stratosphere limit
            temp_at_altitude = 216.65
        return math.sqrt(GAMMA * R_AIR * temp_at_altitude)
    
    def drag_coefficient(self, mach_number):
        """
        Calculate drag coefficient as function of Mach number.
        
        Simplified model:
        - Subsonic (M < 0.8): C_d ≈ 0.3
        - Transonic (0.8 < M < 1.2): C_d increases (wave drag)
        - Supersonic (M > 1.2): C_d ≈ 0.4-0.5
        """
        if mach_number < 0.8:
            return self.base_drag_coefficient
        elif mach_number < 1.2:
            # Transonic drag rise
            return self.base_drag_coefficient + 0.3 * ((mach_number - 0.8) / 0.4)
        else:
            # Supersonic drag
            return self.base_drag_coefficient + 0.3 + 0.1 * (mach_number - 1.2)
    
    def drag_force(self, velocity, altitude, mach):
        """
        Calculate drag force: F_d = 0.5 * ρ * v² * C_d(M) * A
        
        velocity: magnitude of velocity (m/s)
        altitude: current altitude (m)
        mach: Mach number
        """
        rho = self.air_density(altitude)
        cd = self.drag_coefficient(mach)
        return 0.5 * rho * velocity**2 * cd * self.cross_section
    
    def fuel_mass_flow_rate(self):
        """
        Calculate fuel consumption rate (kg/s).
        
        Based on: ṁ = F / (I_sp * g₀)
        where F is thrust, I_sp is specific impulse
        """
        if self.burn_time > 0:
            return self.thrust / (self.specific_impulse * G)
        return 0
    
    def simulate_trajectory(self, dt=0.01):
        """
        Simulate the complete trajectory using numerical integration.
        
        This uses the Euler method to solve the equations of motion:
        - Force balance in x and y directions
        - Accounting for gravity, drag, ramjet thrust, and wind
        - Variable mass due to fuel consumption
        - Mach-dependent drag
        
        Returns trajectory data and performance metrics.
        """
        # Initial conditions
        angle_rad = math.radians(self.launch_angle)
        vx = self.v0 * math.cos(angle_rad)  # Horizontal velocity
        vy = self.v0 * math.sin(angle_rad)  # Vertical velocity
        x = 0  # Horizontal position
        y = 0  # Vertical position (altitude)
        t = 0  # Time
        mass = self.initial_mass
        
        # Tracking arrays
        trajectory_x = [x]
        trajectory_y = [y]
        trajectory_t = [t]
        velocity_data = [self.v0]
        mach_data = []
        
        # Performance tracking
        max_altitude = 0
        max_velocity = self.v0
        max_mach = 0
        fuel_consumed = 0
        mass_flow_rate = self.fuel_mass_flow_rate()
        
        # Simulation loop
        while y >= 0:  # Continue until impact
            # Calculate Mach number
            sound_speed = self.speed_of_sound(y)
            v = math.sqrt(vx**2 + vy**2)
            mach = v / sound_speed if sound_speed > 0 else 0
            
            # Relative velocity (accounting for wind)
            vx_rel = vx - self.wind_x
            vy_rel = vy - self.wind_y
            v_rel = math.sqrt(vx_rel**2 + vy_rel**2)
            
            # Drag force (opposes relative motion)
            F_drag = self.drag_force(v_rel, y, mach)
            drag_x = -F_drag * (vx_rel / v_rel) if v_rel > 0 else 0
            drag_y = -F_drag * (vy_rel / v_rel) if v_rel > 0 else 0
            
            # Ramjet thrust (in direction of absolute motion)
            if t < self.burn_time and fuel_consumed < self.fuel_mass:
                thrust_x = self.thrust * (vx / v) if v > 0 else 0
                thrust_y = self.thrust * (vy / v) if v > 0 else 0
                
                # Update fuel consumption
                fuel_consumed += mass_flow_rate * dt
                mass = self.initial_mass - fuel_consumed
            else:
                thrust_x = 0
                thrust_y = 0
            
            # Total acceleration (F = ma)
            ax = (drag_x + thrust_x) / mass
            ay = (drag_y + thrust_y) / mass - G  # Don't forget gravity!
            
            # Update velocities (Euler integration)
            vx += ax * dt
            vy += ay * dt
            
            # Update positions
            x += vx * dt
            y += vy * dt
            t += dt
            
            # Track data
            trajectory_x.append(x)
            trajectory_y.append(y)
            trajectory_t.append(t)
            velocity_data.append(v)
            mach_data.append(mach)
            
            # Update maximums
            max_altitude = max(max_altitude, y)
            max_velocity = max(max_velocity, v)
            max_mach = max(max_mach, mach)
            
            # Safety check to prevent infinite loops
            if t > 300 or x > 100000:  # 5 minutes or 100km
                break
        
        # Calculate impact point and miss distance
        impact_x = trajectory_x[-1]
        impact_y = trajectory_y[-1]  # Should be ~0
        miss_distance = abs(impact_x - self.target_distance)
        
        # Calculate performance metrics
        average_thrust_to_weight = self.thrust / (self.initial_mass * G) if self.thrust > 0 else 0
        total_impulse = self.thrust * self.burn_time
        actual_delta_v = total_impulse / self.initial_mass
        
        # Fuel efficiency
        if fuel_consumed > 0:
            effective_isp = total_impulse / (fuel_consumed * G)
        else:
            effective_isp = 0
        
        # Downsample factor
        downsample = 10
        
        return {
            'trajectory': {
                'x': [round(xi, 2) for xi in trajectory_x[::downsample]],
                'y': [round(yi, 2) for yi in trajectory_y[::downsample]],
                't': [round(ti, 2) for ti in trajectory_t[::downsample]],
                'mach': [round(mi, 2) for mi in mach_data[::downsample]]
            },
            'impact': {
                'distance': round(impact_x, 2),
                'elevation': round(impact_y, 2),
                'miss_distance': round(miss_distance, 2),
                'flight_time': round(t, 2)
            },
            'performance': {
                'max_altitude': round(max_altitude, 2),
                'max_velocity': round(max_velocity, 2),
                'max_mach': round(max_mach, 2),
                'thrust_to_weight': round(average_thrust_to_weight, 3),
                'delta_v': round(actual_delta_v, 2),
                'fuel_consumed': round(fuel_consumed, 2),
                'effective_isp': round(effective_isp, 2),
                'burnout_distance': round(trajectory_x[int(self.burn_time/dt)] if self.burn_time/dt < len(trajectory_x) else impact_x, 2)
            },
            'environment': {
                'wind_speed': self.wind_speed,
                'wind_direction': self.wind_direction,
                'temperature': self.temperature
            },
            'target': {
                'distance': self.target_distance,
                'elevation': self.target_elevation,
                'hit': miss_distance < 50  # Within 50m is considered a hit
            }
        }


@app.route('/')
def index():
    """Serve the main interface page."""
    return render_template('index.html')


@app.route('/ramjet')
def ramjet():
    """Serve the ramjet calculator interface."""
    return render_template('ramjet_calculator.html')


@app.route('/calculate', methods=['POST'])
def calculate():
    """
    Calculate trajectory based on user inputs.
    
    Receives JSON data with shell, ramjet, target, and environmental parameters.
    Returns complete trajectory and performance data.
    """
    try:
        data = request.get_json()
        
        # Parse input parameters
        shell_params = {
            'mass': float(data['shell_mass']),
            'diameter': float(data['shell_diameter']),
            'muzzle_velocity': float(data['muzzle_velocity']),
            'launch_angle': float(data['launch_angle'])
        }
        
        ramjet_params = {
            'thrust': float(data['ramjet_thrust']),
            'burn_time': float(data['burn_time']),
            'fuel_mass': float(data['fuel_mass']),
            'specific_impulse': float(data['specific_impulse'])
        }
        
        target_params = {
            'distance': float(data['target_distance']),
            'elevation': float(data['target_elevation'])
        }
        
        # Environmental parameters (optional)
        env_params = {
            'wind_speed': float(data.get('wind_speed', 0)),
            'wind_direction': float(data.get('wind_direction', 90)),
            'temperature': float(data.get('temperature', 15))
        }
        
        # Create simulation and run
        simulator = RamjetArtilleryShell(shell_params, ramjet_params, target_params, env_params)
        results = simulator.simulate_trajectory()
        
        return jsonify({
            'success': True,
            'results': results
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 400


@app.route('/calculate_multiple', methods=['POST'])
def calculate_multiple():
    """
    Calculate multiple scenarios for comparison.
    
    Receives array of scenario configurations.
    Returns results for all scenarios.
    """
    try:
        data = request.get_json()
        scenarios = data.get('scenarios', [])
        
        if not scenarios:
            return jsonify({
                'success': False,
                'error': 'No scenarios provided'
            }), 400
        
        all_results = []
        
        for i, scenario in enumerate(scenarios):
            try:
                shell_params = {
                    'mass': float(scenario['shell_mass']),
                    'diameter': float(scenario['shell_diameter']),
                    'muzzle_velocity': float(scenario['muzzle_velocity']),
                    'launch_angle': float(scenario['launch_angle'])
                }
                
                ramjet_params = {
                    'thrust': float(scenario['ramjet_thrust']),
                    'burn_time': float(scenario['burn_time']),
                    'fuel_mass': float(scenario['fuel_mass']),
                    'specific_impulse': float(scenario['specific_impulse'])
                }
                
                target_params = {
                    'distance': float(scenario['target_distance']),
                    'elevation': float(scenario['target_elevation'])
                }
                
                env_params = {
                    'wind_speed': float(scenario.get('wind_speed', 0)),
                    'wind_direction': float(scenario.get('wind_direction', 90)),
                    'temperature': float(scenario.get('temperature', 15))
                }
                
                # Create simulation and run
                simulator = RamjetArtilleryShell(shell_params, ramjet_params, target_params, env_params)
                results = simulator.simulate_trajectory()
                
                all_results.append({
                    'scenario_id': i,
                    'scenario_name': scenario.get('name', f'Scenario {i+1}'),
                    'results': results
                })
                
            except Exception as e:
                all_results.append({
                    'scenario_id': i,
                    'scenario_name': scenario.get('name', f'Scenario {i+1}'),
                    'error': str(e)
                })
        
        return jsonify({
            'success': True,
            'scenarios': all_results
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 400


@app.route('/optimize', methods=['POST'])
def optimize():
    """
    Suggest optimal parameters for hitting a target.
    
    This is a simplified optimization that adjusts launch angle
    based on target distance.
    """
    try:
        data = request.get_json()
        target_distance = float(data['target_distance'])
        muzzle_velocity = float(data['muzzle_velocity'])
        
        # Simple angle estimation using ballistic formula
        # For maximum range: θ = 45°, but we adjust based on conditions
        # This is a simplified approximation
        estimated_angle = 45  # Default
        
        if target_distance > 0:
            # Rough estimate: sin(2θ) = (g*R) / v₀²
            sin_2theta = (G * target_distance) / (muzzle_velocity ** 2)
            if -1 <= sin_2theta <= 1:
                estimated_angle = math.degrees(math.asin(sin_2theta) / 2)
        
        return jsonify({
            'success': True,
            'suggestions': {
                'launch_angle': round(estimated_angle, 1),
                'note': 'This is a simplified estimate. Adjust based on simulation results.'
            }
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 400


@app.route('/artillery_database', methods=['GET'])
def artillery_database():
    """
    Get list of available artillery shells from database.
    """
    try:
        artillery_list = get_artillery_list()
        return jsonify({
            'success': True,
            'artillery': artillery_list
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 400


@app.route('/load_artillery/<artillery_id>', methods=['GET'])
def load_artillery(artillery_id):
    """
    Load parameters for a specific artillery shell.
    """
    try:
        params = get_default_parameters(artillery_id)
        if params is None:
            return jsonify({
                'success': False,
                'error': 'Artillery not found'
            }), 404
        
        return jsonify({
            'success': True,
            'parameters': params
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 400


@app.route('/optimize_sweep', methods=['POST'])
def optimize_sweep():
    """
    Parametric sweep optimization.
    
    Varies one parameter and measures effect on range/accuracy.
    Returns optimal configuration.
    """
    try:
        data = request.get_json()
        
        # Base configuration
        base_config = data.get('base_config', {})
        sweep_param = data.get('sweep_parameter', 'ramjet_thrust')
        sweep_min = float(data.get('sweep_min', 1000))
        sweep_max = float(data.get('sweep_max', 10000))
        sweep_steps = int(data.get('sweep_steps', 20))
        
        # Target for optimization
        target_distance = float(base_config.get('target_distance', 30000))
        
        # Generate sweep values
        sweep_values = np.linspace(sweep_min, sweep_max, sweep_steps)
        
        results = []
        best_config = None
        best_miss = float('inf')
        
        for value in sweep_values:
            # Create configuration with swept parameter
            config = base_config.copy()
            config[sweep_param] = float(value)
            
            try:
                shell_params = {
                    'mass': float(config.get('shell_mass', 50)),
                    'diameter': float(config.get('shell_diameter', 0.155)),
                    'muzzle_velocity': float(config.get('muzzle_velocity', 800)),
                    'launch_angle': float(config.get('launch_angle', 45))
                }
                
                ramjet_params = {
                    'thrust': float(config.get('ramjet_thrust', 5000)),
                    'burn_time': float(config.get('burn_time', 10)),
                    'fuel_mass': float(config.get('fuel_mass', 15)),
                    'specific_impulse': float(config.get('specific_impulse', 1800))
                }
                
                target_params = {
                    'distance': target_distance,
                    'elevation': float(config.get('target_elevation', 0))
                }
                
                env_params = {
                    'wind_speed': float(config.get('wind_speed', 0)),
                    'wind_direction': float(config.get('wind_direction', 90)),
                    'temperature': float(config.get('temperature', 15))
                }
                
                # Run simulation
                simulator = RamjetArtilleryShell(shell_params, ramjet_params, target_params, env_params)
                sim_results = simulator.simulate_trajectory()
                
                miss_distance = sim_results['impact']['miss_distance']
                
                results.append({
                    'parameter_value': float(value),
                    'impact_distance': sim_results['impact']['distance'],
                    'miss_distance': miss_distance,
                    'fuel_consumed': sim_results['performance']['fuel_consumed'],
                    'max_altitude': sim_results['performance']['max_altitude'],
                    'flight_time': sim_results['impact']['flight_time']
                })
                
                # Track best configuration
                if miss_distance < best_miss:
                    best_miss = miss_distance
                    best_config = {
                        'parameter_value': float(value),
                        'impact_distance': sim_results['impact']['distance'],
                        'miss_distance': miss_distance,
                        'config': config
                    }
                    
            except Exception as e:
                results.append({
                    'parameter_value': float(value),
                    'error': str(e)
                })
        
        return jsonify({
            'success': True,
            'sweep_parameter': sweep_param,
            'results': results,
            'best_config': best_config
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 400


@app.route('/export_csv', methods=['POST'])
def export_csv():
    """
    Export trajectory data as CSV file.
    """
    try:
        data = request.get_json()
        results = data.get('results', {})
        
        # Create CSV in memory
        output = io.StringIO()
        writer = csv.writer(output)
        
        # Write header
        writer.writerow(['Distance (m)', 'Altitude (m)', 'Time (s)', 'Mach Number'])
        
        # Write trajectory data
        trajectory = results.get('trajectory', {})
        x_data = trajectory.get('x', [])
        y_data = trajectory.get('y', [])
        t_data = trajectory.get('t', [])
        mach_data = trajectory.get('mach', [])
        
        for i in range(len(x_data)):
            writer.writerow([
                x_data[i],
                y_data[i],
                t_data[i],
                mach_data[i] if i < len(mach_data) else 0
            ])
        
        # Write summary metrics
        writer.writerow([])
        writer.writerow(['Summary Metrics'])
        writer.writerow(['Impact Distance (m)', results.get('impact', {}).get('distance', 0)])
        writer.writerow(['Miss Distance (m)', results.get('impact', {}).get('miss_distance', 0)])
        writer.writerow(['Flight Time (s)', results.get('impact', {}).get('flight_time', 0)])
        writer.writerow(['Max Altitude (m)', results.get('performance', {}).get('max_altitude', 0)])
        writer.writerow(['Max Velocity (m/s)', results.get('performance', {}).get('max_velocity', 0)])
        writer.writerow(['Max Mach', results.get('performance', {}).get('max_mach', 0)])
        writer.writerow(['Fuel Consumed (kg)', results.get('performance', {}).get('fuel_consumed', 0)])
        
        # Prepare response
        output.seek(0)
        return jsonify({
            'success': True,
            'csv_data': output.getvalue(),
            'filename': f'trajectory_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv'
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 400


@app.route('/ramjet_calculate', methods=['POST'])
def ramjet_calculate():
    """
    Calculate ramjet engine parameters.
    
    Receives JSON data with design inputs and returns complete station analysis.
    """
    try:
        data = request.get_json()
        
        # Parse design inputs
        design_inputs = {
            'altitude': float(data.get('altitude', 10000)),
            'mach_number': float(data.get('mach_number', 2.5)),
            'thrust_requirement': float(data.get('thrust_requirement', 5000)),
            'inlet_efficiency': float(data.get('inlet_efficiency', 0.90)),
            'diffuser_efficiency': float(data.get('diffuser_efficiency', 0.95)),
            'combustor_efficiency': float(data.get('combustor_efficiency', 0.98)),
            'nozzle_efficiency': float(data.get('nozzle_efficiency', 0.96)),
            'combustor_pressure_loss': float(data.get('combustor_pressure_loss', 0.05)),
            'target_combustor_temp': float(data.get('target_combustor_temp', 2000)),
            'diffuser_exit_mach': float(data.get('diffuser_exit_mach', 0.25))
        }
        
        # Create calculator and run analysis
        calculator = RamjetCalculator(design_inputs)
        results = calculator.run_complete_analysis()
        
        # Add summary text
        results['summary'] = calculator.get_summary()
        
        return jsonify({
            'success': True,
            'results': results
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 400


@app.route('/ramjet_optimize', methods=['POST'])
def ramjet_optimize():
    """
    Optimize ramjet parameters for target performance.
    
    Varies a single parameter to find optimal value.
    """
    try:
        data = request.get_json()
        
        # Base configuration
        base_config = data.get('base_config', {})
        optimize_param = data.get('optimize_parameter', 'target_combustor_temp')
        param_min = float(data.get('param_min', 1500))
        param_max = float(data.get('param_max', 2500))
        param_steps = int(data.get('param_steps', 20))
        
        # Generate parameter sweep
        param_values = np.linspace(param_min, param_max, param_steps)
        
        results_sweep = []
        best_result = None
        best_isp = 0
        
        for value in param_values:
            try:
                # Create configuration with varied parameter
                config = base_config.copy()
                config[optimize_param] = float(value)
                
                # Set defaults for missing parameters
                design_inputs = {
                    'altitude': float(config.get('altitude', 10000)),
                    'mach_number': float(config.get('mach_number', 2.5)),
                    'thrust_requirement': float(config.get('thrust_requirement', 5000)),
                    'inlet_efficiency': float(config.get('inlet_efficiency', 0.90)),
                    'diffuser_efficiency': float(config.get('diffuser_efficiency', 0.95)),
                    'combustor_efficiency': float(config.get('combustor_efficiency', 0.98)),
                    'nozzle_efficiency': float(config.get('nozzle_efficiency', 0.96)),
                    'combustor_pressure_loss': float(config.get('combustor_pressure_loss', 0.05)),
                    'target_combustor_temp': float(config.get('target_combustor_temp', 2000)),
                    'diffuser_exit_mach': float(config.get('diffuser_exit_mach', 0.25))
                }
                
                # Run calculation
                calculator = RamjetCalculator(design_inputs)
                calc_results = calculator.run_complete_analysis()
                
                perf = calc_results['performance']
                
                results_sweep.append({
                    'parameter_value': float(value),
                    'thrust': perf['thrust_net'],
                    'isp': perf['specific_impulse'],
                    'tsfc': perf['TSFC'],
                    'fuel_air_ratio': perf['fuel_air_ratio'],
                    'overall_efficiency': perf['overall_efficiency']
                })
                
                # Track best by specific impulse
                if perf['specific_impulse'] > best_isp:
                    best_isp = perf['specific_impulse']
                    best_result = {
                        'parameter_value': float(value),
                        'performance': perf,
                        'config': config
                    }
                    
            except Exception as e:
                results_sweep.append({
                    'parameter_value': float(value),
                    'error': str(e)
                })
        
        return jsonify({
            'success': True,
            'optimize_parameter': optimize_param,
            'results': results_sweep,
            'best_result': best_result
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 400


@app.route('/ramjet_off_design', methods=['POST'])
def ramjet_off_design():
    """
    Calculate off-design performance at different Mach numbers.
    """
    try:
        data = request.get_json()
        
        # Base configuration (designed at specific Mach)
        base_config = data.get('base_config', {})
        mach_min = float(data.get('mach_min', 1.5))
        mach_max = float(data.get('mach_max', 3.5))
        mach_steps = int(data.get('mach_steps', 20))
        
        # Generate Mach sweep
        mach_values = np.linspace(mach_min, mach_max, mach_steps)
        
        off_design_results = []
        
        for mach in mach_values:
            try:
                # Create configuration at this Mach number
                config = base_config.copy()
                config['mach_number'] = float(mach)
                
                # Set defaults
                design_inputs = {
                    'altitude': float(config.get('altitude', 10000)),
                    'mach_number': float(mach),
                    'thrust_requirement': float(config.get('thrust_requirement', 5000)),
                    'inlet_efficiency': float(config.get('inlet_efficiency', 0.90)),
                    'diffuser_efficiency': float(config.get('diffuser_efficiency', 0.95)),
                    'combustor_efficiency': float(config.get('combustor_efficiency', 0.98)),
                    'nozzle_efficiency': float(config.get('nozzle_efficiency', 0.96)),
                    'combustor_pressure_loss': float(config.get('combustor_pressure_loss', 0.05)),
                    'target_combustor_temp': float(config.get('target_combustor_temp', 2000)),
                    'diffuser_exit_mach': float(config.get('diffuser_exit_mach', 0.25))
                }
                
                # Run calculation
                calculator = RamjetCalculator(design_inputs)
                calc_results = calculator.run_complete_analysis()
                
                perf = calc_results['performance']
                
                off_design_results.append({
                    'mach_number': float(mach),
                    'thrust': perf['thrust_net'],
                    'isp': perf['specific_impulse'],
                    'tsfc': perf['TSFC'],
                    'mass_flow_air': perf['mass_flow_air'],
                    'overall_efficiency': perf['overall_efficiency']
                })
                
            except Exception as e:
                off_design_results.append({
                    'mach_number': float(mach),
                    'error': str(e)
                })
        
        return jsonify({
            'success': True,
            'results': off_design_results
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 400


if __name__ == '__main__':
    print("\n" + "="*60)
    print("  Ramjet Artillery Shell Analysis System")
    print("="*60)
    print("\n  Available Interfaces:")
    print("  - Trajectory Simulator: http://localhost:5001")
    print("  - Ramjet Engine Calculator: http://localhost:5001/ramjet")
    print("\n  Starting server...")
    print("  Press Ctrl+C to stop the server\n")
    app.run(debug=True, host='0.0.0.0', port=5001)

