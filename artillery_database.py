"""
Artillery Shell Database
========================

Real-world artillery shell specifications for comparison and loading.
Data sourced from publicly available military specifications.
"""

ARTILLERY_DATABASE = {
    "M795_155mm": {
        "name": "M795 155mm (Standard NATO)",
        "description": "Standard NATO 155mm artillery projectile",
        "shell_mass": 47,  # kg
        "diameter": 0.155,  # m
        "muzzle_velocity": 827,  # m/s (depends on charge)
        "typical_range": 24000,  # m (without assistance)
        "note": "Most common NATO artillery round. This is WITHOUT ramjet."
    },
    "M795_ramjet_small": {
        "name": "M795 + Small Ramjet (Hypothetical)",
        "description": "M795 with modest ramjet upgrade",
        "shell_mass": 47,
        "diameter": 0.155,
        "muzzle_velocity": 827,
        "ramjet_thrust": 3000,  # N
        "burn_time": 8,  # s
        "fuel_mass": 10,  # kg
        "specific_impulse": 1600,
        "note": "Conservative ramjet design for 30-35km range"
    },
    "M795_ramjet_large": {
        "name": "M795 + Large Ramjet (Hypothetical)",
        "description": "M795 with powerful ramjet for extended range",
        "shell_mass": 47,
        "diameter": 0.155,
        "muzzle_velocity": 827,
        "ramjet_thrust": 6000,  # N
        "burn_time": 12,  # s
        "fuel_mass": 18,  # kg
        "specific_impulse": 1800,
        "note": "Aggressive ramjet design for 40-45km range"
    },
    "Excalibur_155mm": {
        "name": "M982 Excalibur 155mm (Guided)",
        "description": "GPS-guided extended range projectile",
        "shell_mass": 48.5,  # kg
        "diameter": 0.155,  # m
        "muzzle_velocity": 790,  # m/s
        "typical_range": 40000,  # m (with base bleed)
        "note": "Uses base bleed and GPS guidance. No ramjet."
    },
    "M107_155mm": {
        "name": "M107 155mm (Legacy)",
        "description": "Older generation 155mm HE projectile",
        "shell_mass": 43.2,  # kg
        "diameter": 0.155,  # m
        "muzzle_velocity": 563,  # m/s
        "typical_range": 11500,  # m
        "note": "Vietnam-era shell, shorter range"
    },
    "M1_105mm": {
        "name": "M1 105mm",
        "description": "Light artillery 105mm projectile",
        "shell_mass": 15,  # kg
        "diameter": 0.105,  # m
        "muzzle_velocity": 494,  # m/s
        "typical_range": 11500,  # m
        "note": "Lighter artillery, more mobile"
    },
    "M1_105mm_ramjet": {
        "name": "M1 105mm + Ramjet (Hypothetical)",
        "description": "105mm with ramjet for extended range",
        "shell_mass": 15,
        "diameter": 0.105,
        "muzzle_velocity": 494,
        "ramjet_thrust": 1500,  # N
        "burn_time": 10,  # s
        "fuel_mass": 5,  # kg
        "specific_impulse": 1500,
        "note": "Compact ramjet design for light artillery"
    },
    "GMLRS": {
        "name": "GMLRS (HIMARS Rocket)",
        "description": "Guided Multiple Launch Rocket System munition",
        "shell_mass": 90,  # kg
        "diameter": 0.227,  # m
        "muzzle_velocity": 0,  # Rocket-powered, not gun-launched
        "typical_range": 70000,  # m
        "note": "This is a rocket, not artillery. Included for comparison."
    },
    "Custom_Light": {
        "name": "Custom Light Shell",
        "description": "Lightweight experimental design",
        "shell_mass": 25,
        "diameter": 0.12,
        "muzzle_velocity": 900,
        "ramjet_thrust": 2000,
        "burn_time": 8,
        "fuel_mass": 6,
        "specific_impulse": 1700,
        "note": "High velocity, light weight concept"
    },
    "Custom_Heavy": {
        "name": "Custom Heavy Shell",
        "description": "Heavy payload, extended range design",
        "shell_mass": 80,
        "diameter": 0.20,
        "muzzle_velocity": 700,
        "ramjet_thrust": 8000,
        "burn_time": 15,
        "fuel_mass": 25,
        "specific_impulse": 2000,
        "note": "Maximum range, heavy ramjet concept"
    }
}


def get_artillery_list():
    """Return list of artillery names for UI dropdown."""
    return [
        {
            'id': key,
            'name': spec['name'],
            'description': spec['description']
        }
        for key, spec in ARTILLERY_DATABASE.items()
    ]


def get_artillery_spec(artillery_id):
    """
    Get full specifications for a specific artillery shell.
    
    Returns dict with all parameters, or None if not found.
    """
    return ARTILLERY_DATABASE.get(artillery_id, None)


def get_default_parameters(artillery_id):
    """
    Get default form parameters for a specific artillery shell.
    
    Returns dict formatted for frontend form population.
    """
    spec = get_artillery_spec(artillery_id)
    if not spec:
        return None
    
    params = {
        'shell_mass': spec['shell_mass'],
        'shell_diameter': spec['diameter'],
        'muzzle_velocity': spec['muzzle_velocity'],
        'launch_angle': 45,  # Standard default
        'ramjet_thrust': spec.get('ramjet_thrust', 0),
        'burn_time': spec.get('burn_time', 0),
        'fuel_mass': spec.get('fuel_mass', 0),
        'specific_impulse': spec.get('specific_impulse', 1800),
        'target_distance': spec.get('typical_range', 25000),
        'target_elevation': 0,
        'wind_speed': 0,
        'wind_direction': 90,
        'temperature': 15
    }
    
    return params

