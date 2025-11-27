// Ramjet Engine Calculator JavaScript

let currentMode = 'design';
let currentResults = null;
let stationChart = null;
let optimizationChart = null;
let offDesignChart = null;

// Initialize on page load
document.addEventListener('DOMContentLoaded', function() {
    initializeEventListeners();
    loadDefaultValues();
});

// Event Listeners
function initializeEventListeners() {
    // Mode selector
    document.querySelectorAll('.mode-btn').forEach(btn => {
        btn.addEventListener('click', function() {
            switchMode(this.dataset.mode);
        });
    });

    // Tab switcher
    document.querySelectorAll('.tab').forEach(tab => {
        tab.addEventListener('click', function() {
            switchTab(this);
        });
    });

    // Calculate button
    document.getElementById('calculateBtn').addEventListener('click', calculate);

    // Export button
    document.getElementById('exportResultsBtn').addEventListener('click', exportResults);

    // Reset button
    document.getElementById('resetBtn').addEventListener('click', loadDefaultValues);
}

// Mode switching
function switchMode(mode) {
    currentMode = mode;

    // Update button states
    document.querySelectorAll('.mode-btn').forEach(btn => {
        btn.classList.remove('active');
        if (btn.dataset.mode === mode) {
            btn.classList.add('active');
        }
    });

    // Show/hide input sections
    document.getElementById('design-inputs').style.display = mode === 'design' ? 'block' : 'none';
    document.getElementById('optimization-inputs').style.display = mode === 'optimize' ? 'block' : 'none';
    document.getElementById('offdesign-inputs').style.display = mode === 'offdesign' ? 'block' : 'none';

    // Hide all result sections initially
    document.getElementById('results').style.display = 'none';
}

// Tab switching
function switchTab(tabElement) {
    const tabName = tabElement.dataset.tab;
    const container = tabElement.closest('.tab-container');

    // Update tab states
    container.querySelectorAll('.tab').forEach(tab => {
        tab.classList.remove('active');
    });
    tabElement.classList.add('active');

    // Update content visibility
    container.querySelectorAll('.tab-content').forEach(content => {
        content.classList.remove('active');
    });
    container.querySelector(`#tab-${tabName}`).classList.add('active');
}

// Load default values
function loadDefaultValues() {
    document.getElementById('altitude').value = 10000;
    document.getElementById('mach_number').value = 2.5;
    document.getElementById('thrust_requirement').value = 5000;
    document.getElementById('inlet_efficiency').value = 0.90;
    document.getElementById('diffuser_efficiency').value = 0.95;
    document.getElementById('combustor_efficiency').value = 0.98;
    document.getElementById('nozzle_efficiency').value = 0.96;
    document.getElementById('combustor_pressure_loss').value = 0.05;
    document.getElementById('target_combustor_temp').value = 2000;
    document.getElementById('diffuser_exit_mach').value = 0.25;
}

// Get current input values
function getInputValues() {
    return {
        altitude: parseFloat(document.getElementById('altitude').value),
        mach_number: parseFloat(document.getElementById('mach_number').value),
        thrust_requirement: parseFloat(document.getElementById('thrust_requirement').value),
        inlet_efficiency: parseFloat(document.getElementById('inlet_efficiency').value),
        diffuser_efficiency: parseFloat(document.getElementById('diffuser_efficiency').value),
        combustor_efficiency: parseFloat(document.getElementById('combustor_efficiency').value),
        nozzle_efficiency: parseFloat(document.getElementById('nozzle_efficiency').value),
        combustor_pressure_loss: parseFloat(document.getElementById('combustor_pressure_loss').value),
        target_combustor_temp: parseFloat(document.getElementById('target_combustor_temp').value),
        diffuser_exit_mach: parseFloat(document.getElementById('diffuser_exit_mach').value)
    };
}

// Main calculation function
async function calculate() {
    // Show loading
    document.getElementById('loading').style.display = 'block';
    document.getElementById('error').style.display = 'none';
    document.getElementById('results').style.display = 'none';

    try {
        if (currentMode === 'design') {
            await calculateDesign();
        } else if (currentMode === 'optimize') {
            await calculateOptimization();
        } else if (currentMode === 'offdesign') {
            await calculateOffDesign();
        }
    } catch (error) {
        showError(error.message);
    } finally {
        document.getElementById('loading').style.display = 'none';
    }
}

// Design mode calculation
async function calculateDesign() {
    const inputs = getInputValues();

    const response = await fetch('/ramjet_calculate', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify(inputs)
    });

    const data = await response.json();

    if (!data.success) {
        throw new Error(data.error);
    }

    currentResults = data.results;
    displayDesignResults(data.results);
}

// Display design results
function displayDesignResults(results) {
    document.getElementById('results').style.display = 'block';
    document.getElementById('optimizationResults').style.display = 'none';
    document.getElementById('offDesignResults').style.display = 'none';

    // Performance summary
    displayPerformanceSummary(results.performance);

    // Station chart
    displayStationChart(results.stations);

    // Station details
    displayStationDetails(results.stations);

    // Geometry data
    displayGeometryData(results.stations, results.performance);

    // Text summary
    document.getElementById('textSummary').textContent = results.summary;
}

// Display performance summary
function displayPerformanceSummary(performance) {
    const container = document.getElementById('performanceSummary');
    container.innerHTML = '';

    const metrics = [
        { label: 'Net Thrust', value: performance.thrust_net.toFixed(1), unit: 'N' },
        { label: 'Specific Impulse', value: performance.specific_impulse.toFixed(1), unit: 's' },
        { label: 'TSFC', value: performance.TSFC.toFixed(4), unit: 'kg/(N·hr)' },
        { label: 'Thermal Efficiency', value: (performance.thermal_efficiency * 100).toFixed(1), unit: '%' },
        { label: 'Propulsive Efficiency', value: (performance.propulsive_efficiency * 100).toFixed(1), unit: '%' },
        { label: 'Overall Efficiency', value: (performance.overall_efficiency * 100).toFixed(1), unit: '%' },
        { label: 'Air Mass Flow', value: performance.mass_flow_air.toFixed(3), unit: 'kg/s' },
        { label: 'Fuel Mass Flow', value: performance.fuel_flow.toFixed(4), unit: 'kg/s' },
        { label: 'Fuel-Air Ratio', value: performance.fuel_air_ratio.toFixed(4), unit: '' },
        { label: 'Equivalence Ratio', value: performance.equivalence_ratio.toFixed(3), unit: '' }
    ];

    metrics.forEach(metric => {
        const item = document.createElement('div');
        item.className = 'metric-item';
        item.innerHTML = `
            <div class="metric-label">${metric.label}</div>
            <div class="metric-value">${metric.value}<span class="metric-unit">${metric.unit}</span></div>
        `;
        container.appendChild(item);
    });
}

// Display station chart
function displayStationChart(stations) {
    const ctx = document.getElementById('stationChart').getContext('2d');

    // Destroy existing chart
    if (stationChart) {
        stationChart.destroy();
    }

    // Prepare data
    const stationNumbers = Object.keys(stations).sort((a, b) => a - b);
    const pressureData = stationNumbers.map(s => stations[s].P / 1000); // kPa
    const tempData = stationNumbers.map(s => stations[s].T);
    const machData = stationNumbers.map(s => stations[s].M);

    stationChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: stationNumbers.map(s => `Station ${s}`),
            datasets: [
                {
                    label: 'Pressure (kPa)',
                    data: pressureData,
                    borderColor: 'rgb(102, 126, 234)',
                    backgroundColor: 'rgba(102, 126, 234, 0.1)',
                    yAxisID: 'y',
                },
                {
                    label: 'Temperature (K)',
                    data: tempData,
                    borderColor: 'rgb(237, 100, 166)',
                    backgroundColor: 'rgba(237, 100, 166, 0.1)',
                    yAxisID: 'y1',
                },
                {
                    label: 'Mach Number',
                    data: machData,
                    borderColor: 'rgb(72, 187, 120)',
                    backgroundColor: 'rgba(72, 187, 120, 0.1)',
                    yAxisID: 'y2',
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            interaction: {
                mode: 'index',
                intersect: false,
            },
            plugins: {
                title: {
                    display: true,
                    text: 'Station Properties'
                },
                legend: {
                    display: true,
                    position: 'top'
                }
            },
            scales: {
                y: {
                    type: 'linear',
                    display: true,
                    position: 'left',
                    title: {
                        display: true,
                        text: 'Pressure (kPa)'
                    }
                },
                y1: {
                    type: 'linear',
                    display: true,
                    position: 'right',
                    title: {
                        display: true,
                        text: 'Temperature (K)'
                    },
                    grid: {
                        drawOnChartArea: false,
                    },
                },
                y2: {
                    type: 'linear',
                    display: false,
                    position: 'right',
                }
            }
        }
    });
}

// Display station details
function displayStationDetails(stations) {
    const container = document.getElementById('stationDetails');
    container.innerHTML = '';

    const stationNumbers = Object.keys(stations).sort((a, b) => a - b);

    stationNumbers.forEach(stationNum => {
        const station = stations[stationNum];
        
        const item = document.createElement('div');
        item.className = 'station-item';
        
        const header = document.createElement('div');
        header.className = 'station-header';
        header.innerHTML = `
            <span>Station ${stationNum}: ${station.name}</span>
            <span class="toggle-arrow">▼</span>
        `;
        
        const content = document.createElement('div');
        content.className = 'station-content';
        
        const properties = [
            { name: 'Mach Number', value: station.M?.toFixed(3) || 'N/A' },
            { name: 'Static Temperature', value: station.T ? `${station.T.toFixed(1)} K` : 'N/A' },
            { name: 'Static Pressure', value: station.P ? `${(station.P / 1000).toFixed(2)} kPa` : 'N/A' },
            { name: 'Total Temperature', value: station.Tt ? `${station.Tt.toFixed(1)} K` : 'N/A' },
            { name: 'Total Pressure', value: station.Pt ? `${(station.Pt / 1000).toFixed(2)} kPa` : 'N/A' },
            { name: 'Density', value: station.rho ? `${station.rho.toFixed(3)} kg/m³` : 'N/A' },
            { name: 'Velocity', value: station.V ? `${station.V.toFixed(1)} m/s` : 'N/A' },
            { name: 'Area', value: station.A ? `${(station.A * 10000).toFixed(2)} cm²` : 'N/A' }
        ];
        
        properties.forEach(prop => {
            const propDiv = document.createElement('div');
            propDiv.className = 'station-property';
            propDiv.innerHTML = `
                <span class="property-name">${prop.name}</span>
                <span class="property-value">${prop.value}</span>
            `;
            content.appendChild(propDiv);
        });
        
        header.addEventListener('click', function() {
            content.classList.toggle('active');
            header.querySelector('.toggle-arrow').classList.toggle('active');
        });
        
        item.appendChild(header);
        item.appendChild(content);
        container.appendChild(item);
    });
}

// Display geometry data
function displayGeometryData(stations, performance) {
    const container = document.getElementById('geometryData');
    container.innerHTML = '';

    const geometryMetrics = [
        { label: 'Inlet Capture Area (A1)', value: (stations[1].A * 10000).toFixed(2), unit: 'cm²' },
        { label: 'Diffuser Exit Area (A3)', value: (stations[3].A * 10000).toFixed(2), unit: 'cm²' },
        { label: 'Throat Area (A5)', value: (stations[5].A * 10000).toFixed(2), unit: 'cm²' },
        { label: 'Exit Area (A6)', value: (stations[6].A * 10000).toFixed(2), unit: 'cm²' },
        { label: 'Area Ratio (A6/A5)', value: (stations[6].A / stations[5].A).toFixed(2), unit: '' },
        { label: 'Exit Velocity', value: stations[6].V.toFixed(1), unit: 'm/s' }
    ];

    geometryMetrics.forEach(metric => {
        const item = document.createElement('div');
        item.className = 'metric-item';
        item.innerHTML = `
            <div class="metric-label">${metric.label}</div>
            <div class="metric-value">${metric.value}<span class="metric-unit">${metric.unit}</span></div>
        `;
        container.appendChild(item);
    });
}

// Optimization calculation
async function calculateOptimization() {
    const baseConfig = getInputValues();
    const optimizeParam = document.getElementById('optimize_parameter').value;
    const paramMin = parseFloat(document.getElementById('param_min').value);
    const paramMax = parseFloat(document.getElementById('param_max').value);
    const paramSteps = parseInt(document.getElementById('param_steps').value);

    const response = await fetch('/ramjet_optimize', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({
            base_config: baseConfig,
            optimize_parameter: optimizeParam,
            param_min: paramMin,
            param_max: paramMax,
            param_steps: paramSteps
        })
    });

    const data = await response.json();

    if (!data.success) {
        throw new Error(data.error);
    }

    displayOptimizationResults(data);
}

// Display optimization results
function displayOptimizationResults(data) {
    document.getElementById('results').style.display = 'block';
    document.getElementById('optimizationResults').style.display = 'block';
    document.getElementById('offDesignResults').style.display = 'none';

    // Best result summary
    const bestResult = data.best_result;
    const content = document.getElementById('optResultsContent');
    content.innerHTML = `
        <div class="metric-item">
            <div class="metric-label">Optimal ${data.optimize_parameter.replace(/_/g, ' ')}</div>
            <div class="metric-value highlight-success">${bestResult.parameter_value.toFixed(2)}</div>
        </div>
        <div class="metric-item">
            <div class="metric-label">Best Specific Impulse</div>
            <div class="metric-value highlight-success">${bestResult.performance.specific_impulse.toFixed(1)} <span class="metric-unit">s</span></div>
        </div>
        <div class="metric-item">
            <div class="metric-label">Net Thrust</div>
            <div class="metric-value">${bestResult.performance.thrust_net.toFixed(1)} <span class="metric-unit">N</span></div>
        </div>
        <div class="metric-item">
            <div class="metric-label">TSFC</div>
            <div class="metric-value">${bestResult.performance.TSFC.toFixed(4)} <span class="metric-unit">kg/(N·hr)</span></div>
        </div>
    `;

    // Optimization chart
    displayOptimizationChart(data);
}

// Display optimization chart
function displayOptimizationChart(data) {
    const ctx = document.getElementById('optimizationChart').getContext('2d');

    if (optimizationChart) {
        optimizationChart.destroy();
    }

    const paramValues = data.results.map(r => r.parameter_value);
    const ispValues = data.results.map(r => r.isp);
    const thrustValues = data.results.map(r => r.thrust);
    const tsfcValues = data.results.map(r => r.tsfc);

    optimizationChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: paramValues,
            datasets: [
                {
                    label: 'Specific Impulse (s)',
                    data: ispValues,
                    borderColor: 'rgb(102, 126, 234)',
                    yAxisID: 'y',
                },
                {
                    label: 'Thrust (N)',
                    data: thrustValues,
                    borderColor: 'rgb(237, 100, 166)',
                    yAxisID: 'y1',
                },
                {
                    label: 'TSFC (kg/(N·hr))',
                    data: tsfcValues,
                    borderColor: 'rgb(72, 187, 120)',
                    yAxisID: 'y2',
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                title: {
                    display: true,
                    text: `Optimization: ${data.optimize_parameter.replace(/_/g, ' ')}`
                }
            },
            scales: {
                x: {
                    title: {
                        display: true,
                        text: data.optimize_parameter.replace(/_/g, ' ')
                    }
                },
                y: {
                    type: 'linear',
                    display: true,
                    position: 'left',
                    title: { display: true, text: 'Isp (s)' }
                },
                y1: {
                    type: 'linear',
                    display: true,
                    position: 'right',
                    title: { display: true, text: 'Thrust (N)' },
                    grid: { drawOnChartArea: false }
                },
                y2: {
                    type: 'linear',
                    display: false
                }
            }
        }
    });
}

// Off-design calculation
async function calculateOffDesign() {
    const baseConfig = getInputValues();
    const machMin = parseFloat(document.getElementById('mach_min').value);
    const machMax = parseFloat(document.getElementById('mach_max').value);
    const machSteps = parseInt(document.getElementById('mach_steps').value);

    const response = await fetch('/ramjet_off_design', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({
            base_config: baseConfig,
            mach_min: machMin,
            mach_max: machMax,
            mach_steps: machSteps
        })
    });

    const data = await response.json();

    if (!data.success) {
        throw new Error(data.error);
    }

    displayOffDesignResults(data);
}

// Display off-design results
function displayOffDesignResults(data) {
    document.getElementById('results').style.display = 'block';
    document.getElementById('optimizationResults').style.display = 'none';
    document.getElementById('offDesignResults').style.display = 'block';

    const ctx = document.getElementById('offDesignChart').getContext('2d');

    if (offDesignChart) {
        offDesignChart.destroy();
    }

    const machNumbers = data.results.map(r => r.mach_number);
    const thrustValues = data.results.map(r => r.thrust);
    const ispValues = data.results.map(r => r.isp);
    const massFlowValues = data.results.map(r => r.mass_flow_air);

    offDesignChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: machNumbers,
            datasets: [
                {
                    label: 'Thrust (N)',
                    data: thrustValues,
                    borderColor: 'rgb(102, 126, 234)',
                    yAxisID: 'y',
                },
                {
                    label: 'Specific Impulse (s)',
                    data: ispValues,
                    borderColor: 'rgb(237, 100, 166)',
                    yAxisID: 'y1',
                },
                {
                    label: 'Air Mass Flow (kg/s)',
                    data: massFlowValues,
                    borderColor: 'rgb(72, 187, 120)',
                    yAxisID: 'y2',
                }
            ]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                title: {
                    display: true,
                    text: 'Off-Design Performance vs Mach Number'
                }
            },
            scales: {
                x: {
                    title: {
                        display: true,
                        text: 'Mach Number'
                    }
                },
                y: {
                    type: 'linear',
                    display: true,
                    position: 'left',
                    title: { display: true, text: 'Thrust (N)' }
                },
                y1: {
                    type: 'linear',
                    display: true,
                    position: 'right',
                    title: { display: true, text: 'Isp (s)' },
                    grid: { drawOnChartArea: false }
                },
                y2: {
                    type: 'linear',
                    display: false
                }
            }
        }
    });
}

// Export results
function exportResults() {
    if (!currentResults) {
        alert('No results to export. Please calculate first.');
        return;
    }

    const textContent = document.getElementById('textSummary').textContent;
    const blob = new Blob([textContent], { type: 'text/plain' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `ramjet_results_${new Date().getTime()}.txt`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
}

// Show error message
function showError(message) {
    const errorDiv = document.getElementById('error');
    errorDiv.textContent = `Error: ${message}`;
    errorDiv.style.display = 'block';
}

