"""
ESM206 Mühendislik Mekaniği-II — Backend API
Flask uygulaması: 5 simülasyon endpoint'i sunar.
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import numpy as np
import math

app = Flask(__name__)
CORS(app)


# ============================================================
# Proje 1: Elektrikli Vinç (Doğrusal Hareket)
# ============================================================
def simulate_vinc(m, F_motor, dt=0.01, t_max=10.0):
    t_vals = np.arange(0, t_max, dt)
    y_vals = np.zeros_like(t_vals)
    v_vals = np.zeros_like(t_vals)
    work_vals = np.zeros_like(t_vals)

    g = 9.81
    y, v, work = 0.0, 0.0, 0.0

    for i in range(len(t_vals)):
        y_vals[i] = y
        v_vals[i] = v
        work_vals[i] = work

        a = (F_motor - m * g) / m
        v_new = v + a * dt
        y_new = y + v * dt
        work_new = work + F_motor * (y_new - y)

        if y_new < 0:
            y_new = 0.0
            v_new = 0.0
            work_new = work

        y, v, work = y_new, v_new, work_new

    return t_vals, y_vals, v_vals, work_vals


@app.route('/api/simulate/vinc', methods=['POST'])
def api_vinc():
    data = request.get_json() or {}
    m = float(data.get('m', 100.0))
    F_motor = float(data.get('F_motor', 1200.0))

    t, y, v, w = simulate_vinc(m, F_motor)

    # Downsample for performance (every 10th point)
    step = max(1, len(t) // 200)
    return jsonify({
        't': t[::step].tolist(),
        'y': y[::step].tolist(),
        'v': v[::step].tolist(),
        'work': w[::step].tolist(),
        'params': {'m': m, 'F_motor': F_motor}
    })


# ============================================================
# Proje 2: Baraj Kapağı (Eğik Atış)
# ============================================================
def simulate_baraj(v0, theta_deg, dt=0.01):
    theta = math.radians(theta_deg)
    g = 9.81

    x, y = 0.0, 10.0
    vx = v0 * math.cos(theta)
    vy = v0 * math.sin(theta)

    x_vals, y_vals = [x], [y]
    v_vals = [math.sqrt(vx**2 + vy**2)]
    t_vals = [0.0]
    t = 0.0

    while y >= 0:
        vy_new = vy - g * dt
        x_new = x + vx * dt
        y_new = y + vy * dt

        t += dt
        vy = vy_new
        x = x_new
        y = y_new

        x_vals.append(x)
        y_vals.append(y)
        v_vals.append(math.sqrt(vx**2 + vy**2))
        t_vals.append(t)

    return t_vals, x_vals, y_vals, v_vals


@app.route('/api/simulate/baraj', methods=['POST'])
def api_baraj():
    data = request.get_json() or {}
    v0 = float(data.get('v0', 20.0))
    theta = float(data.get('theta', 30.0))

    t, x, y, v = simulate_baraj(v0, theta)

    step = max(1, len(t) // 200)
    return jsonify({
        't': t[::step],
        'x': x[::step],
        'y': y[::step],
        'v': v[::step],
        'v_carpma': v[-1],
        'ucus_suresi': t[-1],
        'params': {'v0': v0, 'theta': theta}
    })


# ============================================================
# Proje 3: Rüzgar Ölçümü (İzafi Hareket)
# ============================================================
def calculate_wind(v_car, v_wind, angle_wind_deg):
    angle_rad = math.radians(angle_wind_deg)

    v_car_vec = [v_car, 0.0]
    v_wind_vec = [v_wind * math.cos(angle_rad), v_wind * math.sin(angle_rad)]
    v_app_vec = [v_wind_vec[0] - v_car_vec[0], v_wind_vec[1] - v_car_vec[1]]

    app_speed = math.sqrt(v_app_vec[0]**2 + v_app_vec[1]**2)
    app_angle = math.degrees(math.atan2(v_app_vec[1], v_app_vec[0]))

    return v_car_vec, v_wind_vec, v_app_vec, app_speed, app_angle


@app.route('/api/simulate/ruzgar', methods=['POST'])
def api_ruzgar():
    data = request.get_json() or {}
    v_car = float(data.get('v_car', 20.0))
    v_wind = float(data.get('v_wind', 15.0))
    angle = float(data.get('angle', 45.0))

    v_c, v_w, v_a, a_s, a_a = calculate_wind(v_car, v_wind, angle)

    return jsonify({
        'v_car_vec': v_c,
        'v_wind_vec': v_w,
        'v_app_vec': v_a,
        'app_speed': round(a_s, 2),
        'app_angle': round(a_a, 2),
        'params': {'v_car': v_car, 'v_wind': v_wind, 'angle': angle}
    })


# ============================================================
# Proje 4: Güneş Paneli Taşıma Bandı (Kartezyen Kinetik)
# ============================================================
def simulate_gunes(theta_deg, mu, m=10.0, dt=0.01, t_max=5.0):
    theta = math.radians(theta_deg)
    g = 9.81

    t_vals = np.arange(0, t_max, dt)
    x_vals = np.zeros_like(t_vals)
    v_vals = np.zeros_like(t_vals)
    e_lost = np.zeros_like(t_vals)

    x, v, e = 0.0, 0.0, 0.0
    is_sliding = math.sin(theta) > mu * math.cos(theta)

    for i in range(len(t_vals)):
        x_vals[i] = x
        v_vals[i] = v
        e_lost[i] = e

        if is_sliding:
            a = g * math.sin(theta) - mu * g * math.cos(theta)
            f_fric = mu * m * g * math.cos(theta)

            v_new = v + a * dt
            x_new = x + v * dt
            e_new = e + f_fric * (x_new - x)

            x, v, e = x_new, v_new, e_new

    return t_vals, x_vals, v_vals, e_lost, is_sliding


@app.route('/api/simulate/gunes_paneli', methods=['POST'])
def api_gunes():
    data = request.get_json() or {}
    theta = float(data.get('theta', 20.0))
    mu = float(data.get('mu', 0.3))

    t, x, v, e, is_slid = simulate_gunes(theta, mu)

    step = max(1, len(t) // 200)
    return jsonify({
        't': t[::step].tolist(),
        'x': x[::step].tolist(),
        'v': v[::step].tolist(),
        'e_lost': e[::step].tolist(),
        'is_sliding': is_slid,
        'total_energy_lost': round(float(e[-1]), 2),
        'params': {'theta': theta, 'mu': mu}
    })


# ============================================================
# Proje 5: Santrifüj Regülatör (Polar Kinetik)
# ============================================================
def simulate_santrifuj(omega, m_fly, M_sleeve=5.0, L=1.0, dt=0.01, t_max=10.0):
    t_vals = np.arange(0, t_max, dt)
    phi_vals = np.zeros_like(t_vals)
    an_vals = np.zeros_like(t_vals)

    g = 9.81
    c = 2.0

    phi, phi_dot = 0.01, 0.0

    for i in range(len(t_vals)):
        phi_vals[i] = phi
        r = L * math.sin(phi)
        an_vals[i] = r * (omega**2)

        term_g = (g / L) * ((M_sleeve + m_fly) / m_fly)
        phi_ddot = (omega**2) * math.sin(phi) * math.cos(phi) - term_g * math.sin(phi) - c * phi_dot

        phi_dot_new = phi_dot + phi_ddot * dt
        phi_new = phi + phi_dot * dt

        if phi_new < 0:
            phi_new = 0.0
            phi_dot_new = 0.0
        if phi_new > math.pi / 2 - 0.01:
            phi_new = math.pi / 2 - 0.01
            phi_dot_new = 0.0

        phi, phi_dot = phi_new, phi_dot_new

    return t_vals, phi_vals, an_vals


@app.route('/api/simulate/santrifuj', methods=['POST'])
def api_santrifuj():
    data = request.get_json() or {}
    omega = float(data.get('omega', 5.0))
    m_fly = float(data.get('m_fly', 2.0))

    t, phi, an = simulate_santrifuj(omega, m_fly)

    step = max(1, len(t) // 200)
    phi_deg = [math.degrees(p) for p in phi[::step]]

    return jsonify({
        't': t[::step].tolist(),
        'phi_deg': phi_deg,
        'an': an[::step].tolist(),
        'final_angle': round(math.degrees(phi[-1]), 1),
        'final_an': round(float(an[-1]), 2),
        'params': {'omega': omega, 'm_fly': m_fly}
    })


# ============================================================
# Health Check
# ============================================================
@app.route('/api/health', methods=['GET'])
def health():
    return jsonify({'status': 'ok', 'service': 'ESM206 Simulation API'})


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
