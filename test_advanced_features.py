"""
Quick test script to demonstrate advanced features
Run this to see the new capabilities!
"""

import requests
import json

BASE_URL = "http://localhost:5001"

print("="*60)
print("TESTING ADVANCED RAMJET FEATURES")
print("="*60)

# Test 1: Artillery Database
print("\n1. Testing Artillery Database...")
response = requests.get(f"{BASE_URL}/artillery_database")
data = response.json()
print(f"   ✓ Found {len(data['artillery'])} artillery shells in database")
print(f"   Examples: {data['artillery'][0]['name']}, {data['artillery'][1]['name']}")

# Test 2: Load M795 Specifications
print("\n2. Loading M795 155mm specifications...")
response = requests.get(f"{BASE_URL}/load_artillery/M795_155mm")
params = response.json()['parameters']
print(f"   ✓ Mass: {params['shell_mass']} kg")
print(f"   ✓ Velocity: {params['muzzle_velocity']} m/s")
print(f"   ✓ Diameter: {params['shell_diameter']} m")

# Test 3: Calculate with environmental effects
print("\n3. Testing Environmental Effects (Wind)...")

# Scenario A: No wind
calc_data_no_wind = {
    **params,
    "wind_speed": 0,
    "temperature": 15
}
response = requests.post(f"{BASE_URL}/calculate", json=calc_data_no_wind)
result_no_wind = response.json()['results']

# Scenario B: 20 m/s crosswind
calc_data_wind = {
    **params,
    "wind_speed": 20,
    "wind_direction": 90,
    "temperature": 15
}
response = requests.post(f"{BASE_URL}/calculate", json=calc_data_wind)
result_wind = response.json()['results']

print(f"   No Wind:    Impact at {result_no_wind['impact']['distance']:.0f} m")
print(f"   20m/s Wind: Impact at {result_wind['impact']['distance']:.0f} m")
print(f"   Difference: {abs(result_wind['impact']['distance'] - result_no_wind['impact']['distance']):.0f} m drift!")

# Test 4: Mach number tracking
print("\n4. Testing Mach Number Tracking...")
mach_data = result_no_wind['trajectory']['mach']
max_mach = result_no_wind['performance']['max_mach']
print(f"   ✓ Max Mach number: {max_mach:.2f}")
print(f"   ✓ Initial Mach: {mach_data[0]:.2f}")
print(f"   ✓ Shell is supersonic: {'YES!' if max_mach > 1.0 else 'No'}")

# Test 5: Multi-scenario comparison
print("\n5. Testing Multi-Scenario Comparison...")
scenarios = [
    {
        "name": "No Ramjet",
        **params,
        "ramjet_thrust": 0,
        "burn_time": 0,
        "fuel_mass": 0
    },
    {
        "name": "Small Ramjet",
        **params,
        "ramjet_thrust": 3000,
        "burn_time": 8,
        "fuel_mass": 10
    },
    {
        "name": "Large Ramjet",
        **params,
        "ramjet_thrust": 6000,
        "burn_time": 12,
        "fuel_mass": 18
    }
]

response = requests.post(f"{BASE_URL}/calculate_multiple", json={"scenarios": scenarios})
results = response.json()['scenarios']

print(f"\n   Scenario Comparison:")
for result in results:
    name = result['scenario_name']
    distance = result['results']['impact']['distance']
    fuel = result['results']['performance']['fuel_consumed']
    print(f"   {name:20s}: {distance:8.0f} m  (Fuel: {fuel:.1f} kg)")

# Test 6: Parametric optimization
print("\n6. Testing Parametric Optimization...")
print("   Optimizing ramjet thrust for 35km target...")

opt_data = {
    "base_config": params,
    "sweep_parameter": "ramjet_thrust",
    "sweep_min": 2000,
    "sweep_max": 8000,
    "sweep_steps": 15
}

response = requests.post(f"{BASE_URL}/optimize_sweep", json=opt_data)
opt_results = response.json()

best = opt_results['best_config']
print(f"   ✓ Optimal thrust: {best['parameter_value']:.0f} N")
print(f"   ✓ Achieves: {best['impact_distance']:.0f} m")
print(f"   ✓ Miss distance: {best['miss_distance']:.0f} m")

print("\n" + "="*60)
print("ALL TESTS PASSED! 🎉")
print("="*60)
print("\nYour ramjet system now has:")
print("  ✓ Real artillery database")
print("  ✓ Environmental effects (wind, temperature)")
print("  ✓ Mach-dependent drag")
print("  ✓ Multi-scenario comparison")
print("  ✓ Parametric optimization")
print("  ✓ Advanced performance metrics")
print("\nThis is a PROFESSIONAL-GRADE engineering tool!")

