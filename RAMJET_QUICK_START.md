# Ramjet Engine Calculator - Quick Start Guide

## What Is This?

A web-based calculator that designs ramjet engines from scratch. Enter your requirements (altitude, Mach number, thrust), and it calculates everything:
- Air intake size
- Compression ratios
- Fuel requirements
- Combustor temperature
- Nozzle geometry
- Performance (thrust, efficiency, fuel consumption)

Perfect for school projects and understanding how ramjet engines work!

## 5-Minute Quick Start

### Step 1: Start the Application
```bash
cd /Users/feeq/Desktop/Project/areebproject
python3 app.py
```

You'll see:
```
============================================================
  Ramjet Artillery Shell Analysis System
============================================================

  Available Interfaces:
  - Trajectory Simulator: http://localhost:5001
  - Ramjet Engine Calculator: http://localhost:5001/ramjet
```

### Step 2: Open the Calculator
Open your browser and go to:
```
http://localhost:5001/ramjet
```

### Step 3: First Calculation (Use Defaults!)
The calculator already has good default values loaded:
- Altitude: 10,000 m (cruising altitude)
- Mach: 2.5 (supersonic flight)
- Thrust: 5,000 N (artillery shell size)

Just click the big blue button: **"🔬 Calculate"**

### Step 4: Explore the Results!

You'll see:
1. **Performance Summary** (top box)
   - Net Thrust: ~8,000 N
   - Specific Impulse: ~1,630 s
   - Fuel consumption: ~0.5 kg/s

2. **Station Properties Chart**
   - Beautiful graph showing temperature, pressure, Mach through engine

3. **Detailed Station Analysis** (click to expand each)
   - Station 0: Freestream (incoming air)
   - Station 2: After shock (compressed air)
   - Station 4: After combustion (hot gases)
   - Station 6: Nozzle exit (thrust!)

4. **Geometry & Mass Flow**
   - Inlet area: ~430 cm²
   - Throat area: ~290 cm²
   - Exit area: ~450 cm²

5. **Text Summary**
   - Complete calculation report you can copy/paste

## Try These Scenarios

### Scenario 1: Low-Altitude Ramjet
Change these values:
- Altitude: **5000** m (lower altitude)
- Mach: **2.0**
- Click Calculate

**What you'll see**: Higher air density = more thrust, different areas

### Scenario 2: High-Speed Ramjet
- Altitude: **15000** m
- Mach: **3.5** (very fast!)
- Click Calculate

**What you'll see**: Higher Mach = better efficiency, larger shock compression

### Scenario 3: Hot Combustor
- Go to "Combustor" tab
- Target Temperature: **2200** K (hotter!)
- Click Calculate

**What you'll see**: More fuel needed, higher thrust, but check efficiency

## Understanding the Stations

Think of the ramjet as 6 checkpoints:

```
Station 0 → 1 → 2 → 3 → 4 → 5 → 6
[Air in] [Capture] [Shock] [Slow] [Burn] [Throat] [Exit]
```

1. **Station 0**: Freestream
   - The air coming at you from flying fast

2. **Station 1**: Capture
   - Opening that catches the air

3. **Station 2**: Post-Shock
   - Air hits a shock wave and compresses (pressure↑, speed↓)

4. **Station 3**: Diffuser Exit
   - Air slows down more for combustion (need slow air to burn fuel)

5. **Station 4**: Combustor Exit
   - Fuel burned, temperature skyrockets! (T↑↑↑)

6. **Station 5**: Throat
   - Narrowest point, flow is sonic (M=1)

7. **Station 6**: Nozzle Exit
   - Gases accelerate out, creating thrust!

## Key Numbers to Watch

### Specific Impulse (Isp)
- **What it is**: How efficiently you use fuel
- **Good value**: 1,200-2,000 seconds for ramjets
- **Higher = Better**: More thrust per fuel

### Equivalence Ratio (φ)
- **What it is**: How rich/lean the fuel mixture is
- **Sweet spot**: 0.4-0.8
- **Too high**: Wasting fuel, incomplete combustion
- **Too low**: Not enough power

### Fuel-Air Ratio
- **Typical**: 0.02-0.05 (2-5% fuel by weight)
- **Compare**: Stoichiometric (perfect) is ~0.068

### TSFC (Thrust Specific Fuel Consumption)
- **What it is**: Fuel used per thrust per hour
- **Good value**: 0.15-0.30 kg/(N·hr)
- **Lower = Better**: Less fuel for same thrust

## Advanced Features

### Parameter Optimization
1. Click **"Parameter Optimization"** mode button
2. Choose what to optimize (e.g., Combustor Temperature)
3. Set range (e.g., 1500 to 2500 K)
4. Click Calculate

**Result**: Finds the best value for maximum efficiency!

### Off-Design Analysis
1. Click **"Off-Design Analysis"** mode button
2. Set Mach range (e.g., 1.5 to 3.5)
3. Click Calculate

**Result**: Shows how engine performs at different speeds!

## Tips for Your School Presentation

### Setup Before Class
1. Start the app 5 minutes early
2. Load the default case
3. Calculate once to make sure it works
4. Have it open and ready

### Demo Flow (5 minutes)
1. **Introduction** (30 seconds)
   - "This calculates ramjet engine design from requirements"

2. **Show Default Case** (1 minute)
   - Click Calculate
   - "At Mach 2.5 and 10km altitude..."
   - Point to thrust, efficiency, areas

3. **Change One Parameter** (2 minutes)
   - "What if we fly faster?"
   - Change Mach to 3.0
   - Calculate
   - "See how efficiency improves!"

4. **Explain Stations** (1.5 minutes)
   - Expand Station 2: "Shock compresses air"
   - Expand Station 4: "Combustion heats gas"
   - Expand Station 6: "Nozzle accelerates for thrust"

5. **Wrap-up** (30 seconds)
   - "This shows complete ramjet thermodynamics"
   - "All based on real aerospace equations"

### Questions They Might Ask

**Q: How does this compare to a turbojet?**
A: Ramjets are simpler (no moving parts) but only work above Mach 1.5. Turbojets work from zero speed.

**Q: Why does efficiency increase with Mach?**
A: Higher speed = better compression from shock wave = more efficient cycle.

**Q: What's the hardest part of designing a ramjet?**
A: Thermal management! The combustor gets extremely hot (2000+ K). Materials and cooling are critical.

**Q: Can this run on different fuels?**
A: Currently set for kerosene (43 MJ/kg). Could modify for hydrogen (120 MJ/kg) or others.

## Common Mistakes to Avoid

❌ **Setting Mach below 1.5**
- Ramjets don't work well subsonic
- You'll get poor efficiency

❌ **Combustor temp above 2500 K**
- Materials can't handle it
- Unrealistic for real engines

❌ **Altitude above 25,000 m**
- Too little air, thrust drops dramatically

❌ **Forgetting units**
- Areas are in cm² (not m²)
- Pressure in kPa (not Pa)
- Thrust in N (not kN)

✅ **Stick to realistic values:**
- Mach: 2.0-3.5
- Altitude: 5,000-15,000 m
- Combustor: 1800-2200 K
- Efficiencies: 0.85-0.98

## Export Your Results

Click **"📊 Export Results"** to download a text file with:
- All input parameters
- Complete station analysis
- Performance metrics
- Perfect for reports!

## Navigation

- **To Trajectory Simulator**: Click "← Back to Trajectory Simulator" at top
- **Between modes**: Use the three mode buttons
  - Engine Design
  - Parameter Optimization  
  - Off-Design Analysis

## Stopping the Application

When done:
1. Go to Terminal window
2. Press `Ctrl+C`
3. Application stops

To restart: `python3 app.py` again!

## Need Help?

### If something doesn't work:
1. Check that you entered reasonable values
2. Look for error message (red box)
3. Click "🔄 Reset Defaults" to start fresh
4. Make sure the app is running (check Terminal)

### If results look weird:
- Check your inputs (did you put 25000000 instead of 25000?)
- Verify units (altitude in meters, not feet)
- Compare to default case (should be similar if close parameters)

## For More Detail

See **RAMJET_CALCULATOR_README.md** for:
- Complete technical documentation
- Equation explanations
- Validation data
- Design guidelines
- Troubleshooting guide

---

## You're Ready! 🚀

The defaults work great. Just click Calculate and explore!

Have fun designing ramjet engines!

