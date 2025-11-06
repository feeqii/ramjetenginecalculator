/**
 * Ramjet Artillery Shell Interface - Frontend Logic
 * 
 * This file handles:
 * - User input collection
 * - API communication with Flask backend
 * - Results display
 * - Trajectory visualization using Chart.js
 */

// Global chart instance
let trajectoryChart = null;

/**
 * Initialize the application when page loads
 */
document.addEventListener('DOMContentLoaded', function() {
    // Attach event listeners to buttons
    document.getElementById('calculateBtn').addEventListener('click', calculateTrajectory);
    document.getElementById('optimizeBtn').addEventListener('click', optimizeLaunchAngle);
    document.getElementById('resetBtn').addEventListener('click', resetToDefaults);
    
    // Allow Enter key to trigger calculation
    const inputs = document.querySelectorAll('input[type="number"]');
    inputs.forEach(input => {
        input.addEventListener('keypress', function(e) {
            if (e.key === 'Enter') {
                calculateTrajectory();
            }
        });
    });
    
    console.log('Ramjet Artillery Interface initialized');
});

/**
 * Collect all input parameters from the form
 */
function collectInputs() {
    return {
        // Shell parameters
        shell_mass: parseFloat(document.getElementById('shell_mass').value),
        shell_diameter: parseFloat(document.getElementById('shell_diameter').value),
        muzzle_velocity: parseFloat(document.getElementById('muzzle_velocity').value),
        launch_angle: parseFloat(document.getElementById('launch_angle').value),
        
        // Ramjet parameters
        ramjet_thrust: parseFloat(document.getElementById('ramjet_thrust').value),
        burn_time: parseFloat(document.getElementById('burn_time').value),
        fuel_mass: parseFloat(document.getElementById('fuel_mass').value),
        specific_impulse: parseFloat(document.getElementById('specific_impulse').value),
        
        // Target parameters
        target_distance: parseFloat(document.getElementById('target_distance').value),
        target_elevation: parseFloat(document.getElementById('target_elevation').value),
        
        // Environmental parameters (with defaults if elements don't exist)
        wind_speed: document.getElementById('wind_speed') ? parseFloat(document.getElementById('wind_speed').value) : 0,
        wind_direction: document.getElementById('wind_direction') ? parseFloat(document.getElementById('wind_direction').value) : 90,
        temperature: document.getElementById('temperature') ? parseFloat(document.getElementById('temperature').value) : 15
    };
}

/**
 * Validate user inputs
 */
function validateInputs(inputs) {
    const errors = [];
    
    if (inputs.shell_mass <= 0) errors.push("Shell mass must be positive");
    if (inputs.shell_diameter <= 0) errors.push("Shell diameter must be positive");
    if (inputs.muzzle_velocity <= 0) errors.push("Muzzle velocity must be positive");
    if (inputs.launch_angle < 0 || inputs.launch_angle > 90) errors.push("Launch angle must be between 0° and 90°");
    if (inputs.ramjet_thrust < 0) errors.push("Thrust cannot be negative");
    if (inputs.burn_time < 0) errors.push("Burn time cannot be negative");
    if (inputs.fuel_mass < 0) errors.push("Fuel mass cannot be negative");
    if (inputs.specific_impulse < 0) errors.push("Specific impulse cannot be negative");
    if (inputs.target_distance < 0) errors.push("Target distance cannot be negative");
    
    return errors;
}

/**
 * Main calculation function - sends data to backend and displays results
 */
async function calculateTrajectory() {
    // Collect inputs
    const inputs = collectInputs();
    
    // Validate inputs
    const errors = validateInputs(inputs);
    if (errors.length > 0) {
        showError(errors.join('<br>'));
        return;
    }
    
    // Show loading state
    showLoading();
    hideError();
    hideResults();
    
    try {
        // Send calculation request to backend
        const response = await fetch('/calculate', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(inputs)
        });
        
        const data = await response.json();
        
        if (data.success) {
            displayResults(data.results);
        } else {
            showError(data.error || 'Calculation failed');
        }
        
    } catch (error) {
        showError('Error communicating with server: ' + error.message);
    } finally {
        hideLoading();
    }
}

/**
 * Display calculation results
 */
function displayResults(results) {
    // Save results for CSV export
    window.lastResults = results;
    
    // Check if using new grid-based display or old element-based display
    const impactGrid = document.getElementById('impactData');
    const perfGrid = document.getElementById('performanceData');
    
    if (impactGrid && perfGrid) {
        // NEW ADVANCED UI - Use grid display
        impactGrid.innerHTML = `
            <div class="metric-item">
                <span class="metric-label">Impact Distance</span>
                <span class="metric-value">${results.impact.distance.toLocaleString()} m</span>
            </div>
            <div class="metric-item">
                <span class="metric-label">Miss Distance</span>
                <span class="metric-value">${results.impact.miss_distance.toLocaleString()} m</span>
            </div>
            <div class="metric-item">
                <span class="metric-label">Flight Time</span>
                <span class="metric-value">${results.impact.flight_time.toFixed(2)} s</span>
            </div>
            <div class="metric-item">
                <span class="metric-label">Target Hit</span>
                <span class="metric-value" style="color: ${results.target.hit ? '#10b981' : '#ef4444'}; font-weight: bold;">
                    ${results.target.hit ? '✅ HIT' : '❌ MISS'}
                </span>
            </div>
        `;
        
        perfGrid.innerHTML = `
            <div class="metric-item">
                <span class="metric-label">Max Altitude</span>
                <span class="metric-value">${results.performance.max_altitude.toLocaleString()} m</span>
            </div>
            <div class="metric-item">
                <span class="metric-label">Max Velocity</span>
                <span class="metric-value">${results.performance.max_velocity.toLocaleString()} m/s</span>
            </div>
            <div class="metric-item">
                <span class="metric-label">Max Mach Number</span>
                <span class="metric-value" style="color: ${results.performance.max_mach > 1 ? '#10b981' : '#666'}; font-weight: bold;">
                    ${results.performance.max_mach.toFixed(2)} ${results.performance.max_mach > 1 ? '(Supersonic!)' : ''}
                </span>
            </div>
            <div class="metric-item">
                <span class="metric-label">Thrust/Weight</span>
                <span class="metric-value">${results.performance.thrust_to_weight.toFixed(3)}</span>
            </div>
            <div class="metric-item">
                <span class="metric-label">Delta-V</span>
                <span class="metric-value">${results.performance.delta_v.toFixed(2)} m/s</span>
            </div>
            <div class="metric-item">
                <span class="metric-label">Fuel Consumed</span>
                <span class="metric-value">${results.performance.fuel_consumed.toFixed(2)} kg</span>
            </div>
            <div class="metric-item">
                <span class="metric-label">Effective Isp</span>
                <span class="metric-value">${results.performance.effective_isp.toFixed(2)} s</span>
            </div>
        `;
        
        // Environmental effects if available
        if (results.environment && document.getElementById('environmentData')) {
            const envGrid = document.getElementById('environmentData');
            envGrid.innerHTML = `
                <div class="metric-item">
                    <span class="metric-label">Wind Speed</span>
                    <span class="metric-value">${results.environment.wind_speed} m/s</span>
                </div>
                <div class="metric-item">
                    <span class="metric-label">Wind Direction</span>
                    <span class="metric-value">${results.environment.wind_direction}°</span>
                </div>
                <div class="metric-item">
                    <span class="metric-label">Temperature</span>
                    <span class="metric-value">${results.environment.temperature}°C</span>
                </div>
            `;
            document.getElementById('environmentalEffects').style.display = 'block';
        }
        
    } else {
        // OLD UI - Use individual elements
        if (document.getElementById('impact_distance')) {
            document.getElementById('impact_distance').textContent = results.impact.distance.toLocaleString() + ' m';
            document.getElementById('miss_distance').textContent = results.impact.miss_distance.toLocaleString() + ' m';
            document.getElementById('flight_time').textContent = results.impact.flight_time.toFixed(2) + ' s';
            
            const hitElement = document.getElementById('target_hit');
            if (results.target.hit) {
                hitElement.textContent = '✅ HIT';
                hitElement.style.color = '#10b981';
                hitElement.style.fontWeight = 'bold';
            } else {
                hitElement.textContent = '❌ MISS';
                hitElement.style.color = '#ef4444';
                hitElement.style.fontWeight = 'bold';
            }
        }
        
        if (document.getElementById('max_altitude')) {
            document.getElementById('max_altitude').textContent = results.performance.max_altitude.toLocaleString() + ' m';
            document.getElementById('max_velocity').textContent = results.performance.max_velocity.toLocaleString() + ' m/s';
            document.getElementById('thrust_weight').textContent = results.performance.thrust_to_weight.toFixed(3);
            document.getElementById('delta_v').textContent = results.performance.delta_v.toFixed(2) + ' m/s';
            document.getElementById('fuel_consumed').textContent = results.performance.fuel_consumed.toFixed(2) + ' kg';
            document.getElementById('effective_isp').textContent = results.performance.effective_isp.toFixed(2) + ' s';
        }
    }
    
    // Draw trajectory chart
    drawTrajectoryChart(results);
    
    // Show results panel
    showResults();
}

/**
 * Draw the trajectory visualization using Chart.js
 */
function drawTrajectoryChart(results) {
    const ctx = document.getElementById('trajectoryChart').getContext('2d');
    
    // Destroy existing chart if it exists
    if (trajectoryChart) {
        trajectoryChart.destroy();
    }
    
    // Prepare data
    const trajectoryData = results.trajectory.x.map((x, i) => ({
        x: x,
        y: results.trajectory.y[i]
    }));
    
    const targetData = [{
        x: results.target.distance,
        y: results.target.elevation
    }];
    
    const impactData = [{
        x: results.impact.distance,
        y: 0
    }];
    
    // Create chart
    trajectoryChart = new Chart(ctx, {
        type: 'scatter',
        data: {
            datasets: [
                {
                    label: 'Shell Trajectory',
                    data: trajectoryData,
                    borderColor: '#3b82f6',
                    backgroundColor: 'rgba(59, 130, 246, 0.1)',
                    showLine: true,
                    pointRadius: 0,
                    borderWidth: 3,
                    tension: 0.4
                },
                {
                    label: 'Target',
                    data: targetData,
                    backgroundColor: '#10b981',
                    borderColor: '#10b981',
                    pointRadius: 10,
                    pointStyle: 'star',
                    borderWidth: 2
                },
                {
                    label: 'Impact Point',
                    data: impactData,
                    backgroundColor: '#ef4444',
                    borderColor: '#ef4444',
                    pointRadius: 8,
                    pointStyle: 'triangle',
                    borderWidth: 2
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: true,
            aspectRatio: 2,
            plugins: {
                title: {
                    display: true,
                    text: 'Artillery Shell Trajectory',
                    font: {
                        size: 16,
                        weight: 'bold'
                    }
                },
                legend: {
                    display: true,
                    position: 'top'
                },
                tooltip: {
                    callbacks: {
                        label: function(context) {
                            return `Distance: ${context.parsed.x.toFixed(0)} m, Altitude: ${context.parsed.y.toFixed(0)} m`;
                        }
                    }
                }
            },
            scales: {
                x: {
                    title: {
                        display: true,
                        text: 'Distance (m)',
                        font: {
                            size: 14,
                            weight: 'bold'
                        }
                    },
                    ticks: {
                        callback: function(value) {
                            return value.toLocaleString();
                        }
                    }
                },
                y: {
                    title: {
                        display: true,
                        text: 'Altitude (m)',
                        font: {
                            size: 14,
                            weight: 'bold'
                        }
                    },
                    ticks: {
                        callback: function(value) {
                            return value.toLocaleString();
                        }
                    },
                    beginAtZero: true
                }
            }
        }
    });
}

/**
 * Suggest optimal launch angle for hitting target
 */
async function optimizeLaunchAngle() {
    const targetDistance = parseFloat(document.getElementById('target_distance').value);
    const muzzleVelocity = parseFloat(document.getElementById('muzzle_velocity').value);
    
    if (targetDistance <= 0 || muzzleVelocity <= 0) {
        showError('Please enter valid target distance and muzzle velocity');
        return;
    }
    
    showLoading();
    hideError();
    
    try {
        const response = await fetch('/optimize', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                target_distance: targetDistance,
                muzzle_velocity: muzzleVelocity
            })
        });
        
        const data = await response.json();
        
        if (data.success) {
            // Update the launch angle field
            document.getElementById('launch_angle').value = data.suggestions.launch_angle;
            
            // Show notification
            alert(`Suggested launch angle: ${data.suggestions.launch_angle}°\n\n${data.suggestions.note}`);
            
            // Automatically calculate with new angle
            calculateTrajectory();
        } else {
            showError(data.error || 'Optimization failed');
        }
        
    } catch (error) {
        showError('Error communicating with server: ' + error.message);
    } finally {
        hideLoading();
    }
}

/**
 * Reset all inputs to default values
 */
function resetToDefaults() {
    document.getElementById('shell_mass').value = 50;
    document.getElementById('shell_diameter').value = 0.155;
    document.getElementById('muzzle_velocity').value = 800;
    document.getElementById('launch_angle').value = 45;
    
    document.getElementById('ramjet_thrust').value = 5000;
    document.getElementById('burn_time').value = 10;
    document.getElementById('fuel_mass').value = 15;
    document.getElementById('specific_impulse').value = 1800;
    
    document.getElementById('target_distance').value = 25000;
    document.getElementById('target_elevation').value = 0;
    
    hideResults();
    hideError();
}

/**
 * UI State Management Functions
 */
function showLoading() {
    document.getElementById('loading').style.display = 'block';
}

function hideLoading() {
    document.getElementById('loading').style.display = 'none';
}

function showResults() {
    document.getElementById('results').style.display = 'block';
}

function hideResults() {
    document.getElementById('results').style.display = 'none';
}

function showError(message) {
    const errorDiv = document.getElementById('error');
    errorDiv.innerHTML = '<strong>Error:</strong> ' + message;
    errorDiv.style.display = 'block';
}

function hideError() {
    document.getElementById('error').style.display = 'none';
}

/**
 * Load Artillery Database (NEW FEATURE!)
 */
async function loadArtilleryDatabase() {
    try {
        const response = await fetch('/artillery_database');
        const data = await response.json();
        
        if (data.success && document.getElementById('artillery_select')) {
            const select = document.getElementById('artillery_select');
            data.artillery.forEach(art => {
                const option = document.createElement('option');
                option.value = art.id;
                option.textContent = art.name;
                option.title = art.description;
                select.appendChild(option);
            });
        }
    } catch (error) {
        console.log('Artillery database not available');
    }
}

/**
 * Load selected artillery specifications
 */
async function loadArtillerySpecs() {
    const select = document.getElementById('artillery_select');
    if (!select || !select.value) return;
    
    try {
        showLoading();
        const response = await fetch(`/load_artillery/${select.value}`);
        const data = await response.json();
        
        if (data.success) {
            const params = data.parameters;
            
            // Populate form fields
            document.getElementById('shell_mass').value = params.shell_mass;
            document.getElementById('shell_diameter').value = params.shell_diameter;
            document.getElementById('muzzle_velocity').value = params.muzzle_velocity;
            document.getElementById('launch_angle').value = params.launch_angle;
            document.getElementById('ramjet_thrust').value = params.ramjet_thrust;
            document.getElementById('burn_time').value = params.burn_time;
            document.getElementById('fuel_mass').value = params.fuel_mass;
            document.getElementById('specific_impulse').value = params.specific_impulse;
            document.getElementById('target_distance').value = params.target_distance;
            document.getElementById('target_elevation').value = params.target_elevation;
            
            if (document.getElementById('wind_speed')) {
                document.getElementById('wind_speed').value = params.wind_speed;
                document.getElementById('wind_direction').value = params.wind_direction;
                document.getElementById('temperature').value = params.temperature;
            }
            
            alert(`Loaded: ${select.options[select.selectedIndex].text}`);
        }
    } catch (error) {
        showError('Failed to load artillery specifications: ' + error.message);
    } finally {
        hideLoading();
    }
}

/**
 * Export trajectory data as CSV
 */
async function exportCSV() {
    if (!window.lastResults) {
        alert('Please calculate a trajectory first!');
        return;
    }
    
    try {
        const response = await fetch('/export_csv', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({results: window.lastResults})
        });
        
        const data = await response.json();
        
        if (data.success) {
            // Create download link
            const blob = new Blob([data.csv_data], {type: 'text/csv'});
            const url = window.URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = data.filename;
            document.body.appendChild(a);
            a.click();
            document.body.removeChild(a);
            window.URL.revokeObjectURL(url);
            
            alert('CSV exported successfully!');
        }
    } catch (error) {
        showError('Failed to export CSV: ' + error.message);
    }
}

// Initialize advanced features on page load
document.addEventListener('DOMContentLoaded', function() {
    // Load artillery database if element exists
    if (document.getElementById('artillery_select')) {
        loadArtilleryDatabase();
    }
    
    // Attach artillery loader if button exists
    if (document.getElementById('loadArtilleryBtn')) {
        document.getElementById('loadArtilleryBtn').addEventListener('click', loadArtillerySpecs);
    }
    
    // Attach CSV export if button exists
    if (document.getElementById('exportCsvBtn')) {
        document.getElementById('exportCsvBtn').addEventListener('click', exportCSV);
    }
});


// Tab switching functionality
document.addEventListener('DOMContentLoaded', function() {
    // Handle tab switching
    const tabs = document.querySelectorAll('.tab');
    tabs.forEach(tab => {
        tab.addEventListener('click', function() {
            const targetTab = this.getAttribute('data-tab');
            
            // Remove active from all tabs and contents
            document.querySelectorAll('.tab').forEach(t => t.classList.remove('active'));
            document.querySelectorAll('.tab-content').forEach(c => c.classList.remove('active'));
            
            // Add active to clicked tab and corresponding content
            this.classList.add('active');
            document.getElementById('tab-' + targetTab).classList.add('active');
        });
    });
    
    // Handle mode switching (if mode buttons exist)
    const modeButtons = document.querySelectorAll('.mode-btn');
    modeButtons.forEach(btn => {
        btn.addEventListener('click', function() {
            const mode = this.getAttribute('data-mode');
            
            // Update active button
            modeButtons.forEach(b => b.classList.remove('active'));
            this.classList.add('active');
            
            // Show/hide relevant sections
            if (mode === 'single') {
                // Single mode - hide multi-scenario and optimization
                if (document.getElementById('scenario-management')) {
                    document.getElementById('scenario-management').style.display = 'none';
                }
                if (document.getElementById('optimization-settings')) {
                    document.getElementById('optimization-settings').style.display = 'none';
                }
            } else if (mode === 'multi') {
                // Multi mode - show scenarios, hide optimization
                if (document.getElementById('scenario-management')) {
                    document.getElementById('scenario-management').style.display = 'block';
                }
                if (document.getElementById('optimization-settings')) {
                    document.getElementById('optimization-settings').style.display = 'none';
                }
            } else if (mode === 'optimize') {
                // Optimize mode - show optimization, hide scenarios
                if (document.getElementById('scenario-management')) {
                    document.getElementById('scenario-management').style.display = 'none';
                }
                if (document.getElementById('optimization-settings')) {
                    document.getElementById('optimization-settings').style.display = 'block';
                }
            }
        });
    });
});
