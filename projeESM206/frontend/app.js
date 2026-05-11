/* ============================================================
   ESM206 Dashboard — Application Logic
   Chart.js graphs, API calls, slider bindings
   ============================================================ */

// ---- Chart.js Global Config ----
Chart.defaults.color = '#94a3b8';
Chart.defaults.borderColor = 'rgba(99, 102, 241, 0.08)';
Chart.defaults.font.family = "'Inter', sans-serif";
Chart.defaults.font.size = 11;
Chart.defaults.plugins.legend.labels.usePointStyle = true;
Chart.defaults.plugins.legend.labels.pointStyleWidth = 10;
Chart.defaults.animation.duration = 600;
Chart.defaults.animation.easing = 'easeOutQuart';

// ---- Utility: Debounce ----
function debounce(fn, ms) {
    let timer;
    return function (...args) {
        clearTimeout(timer);
        timer = setTimeout(() => fn.apply(this, args), ms);
    };
}

// ---- Chart storage ----
const charts = {};

// ---- Color Palette ----
const colors = {
    blue: { border: '#3b82f6', bg: 'rgba(59, 130, 246, 0.1)' },
    red: { border: '#f43f5e', bg: 'rgba(244, 63, 94, 0.1)' },
    green: { border: '#34d399', bg: 'rgba(52, 211, 153, 0.1)' },
    purple: { border: '#a855f7', bg: 'rgba(168, 85, 247, 0.1)' },
    orange: { border: '#fb923c', bg: 'rgba(251, 146, 60, 0.1)' },
    cyan: { border: '#22d3ee', bg: 'rgba(34, 211, 238, 0.1)' },
};

function makeDataset(label, data, color, fill = true) {
    return {
        label,
        data,
        borderColor: color.border,
        backgroundColor: fill ? color.bg : 'transparent',
        borderWidth: 2,
        pointRadius: 0,
        pointHoverRadius: 4,
        tension: 0.3,
        fill,
    };
}

function createChart(canvasId, type, datasets, xLabel, yLabel, xData) {
    const ctx = document.getElementById(canvasId);
    if (!ctx) return null;

    if (charts[canvasId]) {
        charts[canvasId].destroy();
    }

    const isScatter = type === 'scatter';

    const config = {
        type: isScatter ? 'scatter' : 'line',
        data: isScatter
            ? { datasets }
            : {
                  labels: xData,
                  datasets,
              },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            interaction: {
                mode: 'nearest',
                intersect: false,
            },
            plugins: {
                legend: {
                    display: datasets.length > 1 || isScatter,
                    position: 'top',
                },
                tooltip: {
                    backgroundColor: 'rgba(17, 24, 39, 0.9)',
                    titleColor: '#f1f5f9',
                    bodyColor: '#94a3b8',
                    borderColor: 'rgba(99, 102, 241, 0.3)',
                    borderWidth: 1,
                    cornerRadius: 8,
                    padding: 10,
                },
            },
            scales: {
                x: {
                    title: { display: !!xLabel, text: xLabel, color: '#64748b' },
                    grid: { color: 'rgba(99, 102, 241, 0.06)' },
                },
                y: {
                    title: { display: !!yLabel, text: yLabel, color: '#64748b' },
                    grid: { color: 'rgba(99, 102, 241, 0.06)' },
                },
            },
        },
    };

    charts[canvasId] = new Chart(ctx, config);
    return charts[canvasId];
}

// ============================================================
// Tab Navigation
// ============================================================
document.querySelectorAll('.nav-tab').forEach((tab) => {
    tab.addEventListener('click', () => {
        // Remove active from all tabs and panels
        document.querySelectorAll('.nav-tab').forEach((t) => t.classList.remove('active'));
        document.querySelectorAll('.sim-panel').forEach((p) => p.classList.remove('active'));

        tab.classList.add('active');
        const panelId = 'panel-' + tab.dataset.tab;
        document.getElementById(panelId).classList.add('active');
    });
});

// ============================================================
// Slider Value Display Binding
// ============================================================
function bindSlider(sliderId, displayId, decimals = 0) {
    const slider = document.getElementById(sliderId);
    const display = document.getElementById(displayId);
    if (!slider || !display) return;

    slider.addEventListener('input', () => {
        display.textContent = parseFloat(slider.value).toFixed(decimals);
    });
}

// Bind all sliders
bindSlider('vinc-mass', 'vinc-mass-val');
bindSlider('vinc-force', 'vinc-force-val');
bindSlider('baraj-v0', 'baraj-v0-val');
bindSlider('baraj-theta', 'baraj-theta-val');
bindSlider('ruzgar-vcar', 'ruzgar-vcar-val');
bindSlider('ruzgar-vwind', 'ruzgar-vwind-val');
bindSlider('ruzgar-angle', 'ruzgar-angle-val');
bindSlider('gunes-theta', 'gunes-theta-val');
bindSlider('gunes-mu', 'gunes-mu-val', 2);
bindSlider('santrifuj-omega', 'santrifuj-omega-val', 1);
bindSlider('santrifuj-mass', 'santrifuj-mass-val', 1);

// ============================================================
// API Call Helper
// ============================================================
async function apiCall(endpoint, body) {
    const resp = await fetch('/api/simulate/' + endpoint, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(body),
    });
    if (!resp.ok) throw new Error(`API Error: ${resp.status}`);
    return resp.json();
}

// ============================================================
// Run Simulation (Dispatcher)
// ============================================================
async function runSimulation(type) {
    const btn = document.getElementById(type === 'gunes' ? 'gunes-run' : `${type}-run`);
    const origHTML = btn.innerHTML;
    btn.classList.add('loading');
    btn.innerHTML = '<div class="spinner"></div> Hesaplanıyor...';

    try {
        switch (type) {
            case 'vinc':
                await runVinc();
                break;
            case 'baraj':
                await runBaraj();
                break;
            case 'ruzgar':
                await runRuzgar();
                break;
            case 'gunes':
                await runGunes();
                break;
            case 'santrifuj':
                await runSantrifuj();
                break;
        }
    } catch (err) {
        console.error('Simulation error:', err);
        alert('Simülasyon hatası: ' + err.message);
    } finally {
        btn.classList.remove('loading');
        btn.innerHTML = origHTML;
    }
}

// ============================================================
// Proje 1: Vinç
// ============================================================
async function runVinc() {
    const m = parseFloat(document.getElementById('vinc-mass').value);
    const F = parseFloat(document.getElementById('vinc-force').value);

    const data = await apiCall('vinc', { m, F_motor: F });

    const tLabels = data.t.map((v) => v.toFixed(2));

    createChart(
        'vinc-chart1',
        'line',
        [
            makeDataset('Yükseklik (m)', data.y, colors.blue),
            makeDataset('Hız (m/s)', data.v, colors.red),
        ],
        'Zaman (s)',
        '',
        tLabels
    );

    createChart(
        'vinc-chart2',
        'line',
        [makeDataset('İş (J)', data.work, colors.green)],
        'Zaman (s)',
        'Joule',
        tLabels
    );

    // Metrics
    document.getElementById('vinc-max-y').textContent = Math.max(...data.y).toFixed(1) + ' m';
    document.getElementById('vinc-max-v').textContent = Math.max(...data.v).toFixed(2) + ' m/s';
    document.getElementById('vinc-max-w').textContent = Math.max(...data.work).toFixed(0) + ' J';
    const accel = ((F - m * 9.81) / m).toFixed(2);
    document.getElementById('vinc-accel').textContent = accel + ' m/s²';
}

// ============================================================
// Proje 2: Baraj
// ============================================================
async function runBaraj() {
    const v0 = parseFloat(document.getElementById('baraj-v0').value);
    const theta = parseFloat(document.getElementById('baraj-theta').value);

    const data = await apiCall('baraj', { v0, theta });

    // Scatter plot for trajectory
    const points = data.x.map((xi, i) => ({ x: xi, y: data.y[i] }));

    createChart(
        'baraj-chart1',
        'scatter',
        [
            {
                label: 'Su Yörüngesi',
                data: points,
                borderColor: colors.cyan.border,
                backgroundColor: colors.cyan.bg,
                borderWidth: 2,
                pointRadius: 1.5,
                pointHoverRadius: 5,
                showLine: true,
                tension: 0.3,
                fill: true,
            },
        ],
        'X Mesafesi (m)',
        'Y Yüksekliği (m)',
        null
    );

    document.getElementById('baraj-v-impact').textContent = data.v_carpma.toFixed(2) + ' m/s';
    document.getElementById('baraj-flight').textContent = data.ucus_suresi.toFixed(2) + ' s';
    document.getElementById('baraj-max-y').textContent = Math.max(...data.y).toFixed(1) + ' m';
    document.getElementById('baraj-range').textContent = Math.max(...data.x).toFixed(1) + ' m';
}

// ============================================================
// Proje 3: Rüzgar (Vector Diagram)
// ============================================================
async function runRuzgar() {
    const v_car = parseFloat(document.getElementById('ruzgar-vcar').value);
    const v_wind = parseFloat(document.getElementById('ruzgar-vwind').value);
    const angle = parseFloat(document.getElementById('ruzgar-angle').value);

    const data = await apiCall('ruzgar', { v_car, v_wind, angle });

    // Draw vectors on canvas manually
    drawVectorDiagram(data);

    document.getElementById('ruzgar-app-speed').textContent = data.app_speed.toFixed(2) + ' m/s';
    document.getElementById('ruzgar-app-angle').textContent = data.app_angle.toFixed(1) + '°';
}

function drawVectorDiagram(data) {
    const canvas = document.getElementById('ruzgar-chart1');
    if (!canvas) return;

    // Destroy any existing Chart.js chart
    if (charts['ruzgar-chart1']) {
        charts['ruzgar-chart1'].destroy();
        delete charts['ruzgar-chart1'];
    }

    const ctx = canvas.getContext('2d');
    const W = canvas.parentElement.clientWidth;
    const H = canvas.parentElement.clientHeight;
    canvas.width = W * (window.devicePixelRatio || 1);
    canvas.height = H * (window.devicePixelRatio || 1);
    canvas.style.width = W + 'px';
    canvas.style.height = H + 'px';
    ctx.scale(window.devicePixelRatio || 1, window.devicePixelRatio || 1);

    ctx.clearRect(0, 0, W, H);

    const cx = W / 2;
    const cy = H / 2;

    // Find scale
    const allVecs = [data.v_car_vec, data.v_wind_vec, data.v_app_vec];
    let maxMag = 0;
    allVecs.forEach((v) => {
        const mag = Math.sqrt(v[0] ** 2 + v[1] ** 2);
        if (mag > maxMag) maxMag = mag;
    });
    const scale = maxMag > 0 ? Math.min(W, H) * 0.35 / maxMag : 1;

    // Draw grid
    ctx.strokeStyle = 'rgba(99, 102, 241, 0.08)';
    ctx.lineWidth = 1;
    for (let i = -5; i <= 5; i++) {
        const gx = cx + i * (W / 10);
        ctx.beginPath();
        ctx.moveTo(gx, 0);
        ctx.lineTo(gx, H);
        ctx.stroke();
        const gy = cy + i * (H / 10);
        ctx.beginPath();
        ctx.moveTo(0, gy);
        ctx.lineTo(W, gy);
        ctx.stroke();
    }

    // Axes
    ctx.strokeStyle = 'rgba(99, 102, 241, 0.15)';
    ctx.lineWidth = 1.5;
    ctx.beginPath();
    ctx.moveTo(0, cy);
    ctx.lineTo(W, cy);
    ctx.stroke();
    ctx.beginPath();
    ctx.moveTo(cx, 0);
    ctx.lineTo(cx, H);
    ctx.stroke();

    // Draw arrows
    function drawArrow(fromX, fromY, toX, toY, color, label) {
        const dx = toX - fromX;
        const dy = toY - fromY;
        const len = Math.sqrt(dx * dx + dy * dy);
        if (len < 2) return;

        const headLen = Math.min(12, len * 0.3);
        const angle = Math.atan2(dy, dx);

        ctx.strokeStyle = color;
        ctx.fillStyle = color;
        ctx.lineWidth = 3;
        ctx.lineCap = 'round';

        // Line
        ctx.beginPath();
        ctx.moveTo(fromX, fromY);
        ctx.lineTo(toX, toY);
        ctx.stroke();

        // Arrowhead
        ctx.beginPath();
        ctx.moveTo(toX, toY);
        ctx.lineTo(toX - headLen * Math.cos(angle - 0.4), toY - headLen * Math.sin(angle - 0.4));
        ctx.lineTo(toX - headLen * Math.cos(angle + 0.4), toY - headLen * Math.sin(angle + 0.4));
        ctx.closePath();
        ctx.fill();

        // Label
        ctx.font = "600 12px 'Inter', sans-serif";
        ctx.fillStyle = color;
        const lx = (fromX + toX) / 2 + 8;
        const ly = (fromY + toY) / 2 - 8;
        ctx.fillText(label, lx, ly);
    }

    // Car velocity (note: canvas y is inverted)
    drawArrow(cx, cy, cx + data.v_car_vec[0] * scale, cy - data.v_car_vec[1] * scale, '#f43f5e', 'Araç');
    drawArrow(cx, cy, cx + data.v_wind_vec[0] * scale, cy - data.v_wind_vec[1] * scale, '#3b82f6', 'Rüzgar');
    drawArrow(cx, cy, cx + data.v_app_vec[0] * scale, cy - data.v_app_vec[1] * scale, '#34d399', 'İzafi');

    // Legend
    const legendY = 24;
    const legends = [
        { color: '#f43f5e', label: 'Araç Hızı' },
        { color: '#3b82f6', label: 'Gerçek Rüzgar' },
        { color: '#34d399', label: 'İzafi Rüzgar' },
    ];
    ctx.font = "500 11px 'Inter', sans-serif";
    legends.forEach((leg, i) => {
        const lx = 16;
        const ly = legendY + i * 20;
        ctx.fillStyle = leg.color;
        ctx.fillRect(lx, ly - 6, 12, 4);
        ctx.fillText(leg.label, lx + 18, ly);
    });
}

// ============================================================
// Proje 4: Güneş Paneli
// ============================================================
async function runGunes() {
    const theta = parseFloat(document.getElementById('gunes-theta').value);
    const mu = parseFloat(document.getElementById('gunes-mu').value);

    const data = await apiCall('gunes_paneli', { theta, mu });

    const tLabels = data.t.map((v) => v.toFixed(2));

    createChart(
        'gunes-chart1',
        'line',
        [
            makeDataset('Mesafe (m)', data.x, colors.blue),
            makeDataset('Hız (m/s)', data.v, colors.red),
        ],
        'Zaman (s)',
        '',
        tLabels
    );

    createChart(
        'gunes-chart2',
        'line',
        [makeDataset('Enerji Kaybı (J)', data.e_lost, colors.orange)],
        'Zaman (s)',
        'Joule',
        tLabels
    );

    // Metrics
    const statusEl = document.getElementById('gunes-status');
    if (data.is_sliding) {
        statusEl.textContent = 'Kayıyor';
        statusEl.className = 'metric-value status-sliding';
    } else {
        statusEl.textContent = 'Statik Denge';
        statusEl.className = 'metric-value status-static';
    }
    document.getElementById('gunes-energy').textContent = data.total_energy_lost.toFixed(1) + ' J';
    document.getElementById('gunes-max-v').textContent = Math.max(...data.v).toFixed(2) + ' m/s';
    document.getElementById('gunes-max-x').textContent = Math.max(...data.x).toFixed(1) + ' m';
}

// ============================================================
// Proje 5: Santrifüj
// ============================================================
async function runSantrifuj() {
    const omega = parseFloat(document.getElementById('santrifuj-omega').value);
    const m_fly = parseFloat(document.getElementById('santrifuj-mass').value);

    const data = await apiCall('santrifuj', { omega, m_fly });

    const tLabels = data.t.map((v) => v.toFixed(2));

    createChart(
        'santrifuj-chart1',
        'line',
        [makeDataset('Açı (°)', data.phi_deg, colors.blue)],
        'Zaman (s)',
        'Derece',
        tLabels
    );

    createChart(
        'santrifuj-chart2',
        'line',
        [makeDataset('Normal İvme (m/s²)', data.an, colors.purple)],
        'Zaman (s)',
        'm/s²',
        tLabels
    );

    document.getElementById('santrifuj-final-angle').textContent = data.final_angle + '°';
    document.getElementById('santrifuj-final-an').textContent = data.final_an + ' m/s²';
}

// ============================================================
// Auto-run first simulation on page load
// ============================================================
window.addEventListener('DOMContentLoaded', () => {
    // Small delay to let Chart.js initialize
    setTimeout(() => {
        runSimulation('vinc');
    }, 300);
});
