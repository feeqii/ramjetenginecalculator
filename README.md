# Ramjet Artillery Shell Guidance Interface

A web-based simulation tool for ramjet-powered artillery shells with PKS guidance system.

## What This Application Does

This interface allows you to:
- Input artillery shell and ramjet engine parameters
- Set target coordinates
- Calculate trajectory and impact point
- Visualize the flight path
- Optimize design parameters for better performance

## Setup Instructions (Step-by-Step)

### Step 1: Install Python

1. Check if Python is already installed:
   - Open Terminal (on Mac: press Cmd+Space, type "Terminal")
   - Type: `python3 --version`
   - If you see a version number (like 3.9.x or 3.10.x), you're good!
   - If not, download Python from: https://www.python.org/downloads/

### Step 2: Install Required Packages

1. Open Terminal
2. Navigate to this project folder:
   ```bash
   cd /Users/feeq/Desktop/areebproject
   ```
3. Install the required packages:
   ```bash
   pip3 install -r requirements.txt
   ```

### Step 3: Run the Application

1. In the same Terminal window, type:
   ```bash
   python3 app.py
   ```
2. You should see a message like: "Running on http://127.0.0.1:5000"
3. Open your web browser (Chrome, Firefox, Safari)
4. Go to: http://localhost:5000

### Step 4: Use the Interface

1. Enter your shell parameters (mass, diameter, velocity)
2. Enter ramjet parameters (thrust, burn time, etc.)
3. Set your target location
4. Click "Calculate Trajectory"
5. View the results and trajectory graph!

## Troubleshooting

**Problem: "Command not found: python3"**
- Solution: Install Python from python.org

**Problem: "pip3: command not found"**
- Solution: Try `python3 -m pip install -r requirements.txt`

**Problem: "Port already in use"**
- Solution: Close any other applications using port 5000, or change the port in app.py

## For Your School Presentation

- The interface runs in a web browser, so it's easy to demonstrate
- You can change parameters in real-time to show different scenarios
- The trajectory graph makes it easy to explain your design
- All physics calculations are in `app.py` if you need to show the math

## Understanding the Code

- `app.py` - Contains all the physics calculations (this is where the engineering happens!)
- `templates/index.html` - The structure of the web page
- `static/script.js` - Handles user interactions and updates the graph
- `static/style.css` - Makes everything look professional

## Questions?

The code has lots of comments explaining what each part does. Feel free to experiment and modify values!

