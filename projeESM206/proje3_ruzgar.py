import numpy as np
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider, Button
from fpdf import FPDF
import os
import math

def tr2en(text):
    rep = {'ğ':'g','Ğ':'G','ü':'u','Ü':'U','ş':'s','Ş':'S','ı':'i','İ':'I','ö':'o','Ö':'O','ç':'c','Ç':'C'}
    for k, v in rep.items():
        text = text.replace(k, v)
    return text

def calculate_wind(v_car, v_wind, angle_wind_deg):
    angle_rad = math.radians(angle_wind_deg)
    
    # Arac sadece X yonunde gidiyor
    v_car_vec = np.array([v_car, 0.0])
    
    # Gercek ruzgar
    v_wind_vec = np.array([v_wind * math.cos(angle_rad), v_wind * math.sin(angle_rad)])
    
    # Izafi (Hissedilen) ruzgar = Gercek Ruzgar - Arac Hizi
    v_app_vec = v_wind_vec - v_car_vec
    
    app_speed = np.linalg.norm(v_app_vec)
    app_angle = math.degrees(math.atan2(v_app_vec[1], v_app_vec[0]))
    
    return v_car_vec, v_wind_vec, v_app_vec, app_speed, app_angle

def generate_report(v_car, v_wind, angle_wind_deg, v_app_vec, app_speed, app_angle):
    if not os.path.exists("reports"):
        os.makedirs("reports")
    
    plt.figure(figsize=(6,6))
    plt.quiver(0, 0, v_car, 0, angles='xy', scale_units='xy', scale=1, color='red', label="Arac Hizi")
    plt.quiver(0, 0, v_wind*math.cos(math.radians(angle_wind_deg)), v_wind*math.sin(math.radians(angle_wind_deg)), angles='xy', scale_units='xy', scale=1, color='blue', label="Gercek Ruzgar")
    plt.quiver(0, 0, v_app_vec[0], v_app_vec[1], angles='xy', scale_units='xy', scale=1, color='green', label="Izafi Ruzgar")
    plt.xlim(-50, 50)
    plt.ylim(-50, 50)
    plt.grid()
    plt.legend()
    plt.title(tr2en("Vektorel Ruzgar Analizi"))
    plt.savefig("reports/proje3_temp.png")
    plt.close()

    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("helvetica", style='B', size=16)
    pdf.cell(200, 10, txt=tr2en("Proje 3: Hareketli Arac Ustu Ruzgar Olcumu (Izafi Hareket)"), ln=1, align='C')
    pdf.set_font("helvetica", size=12)
    pdf.ln(10)
    
    pdf.cell(200, 10, txt=tr2en(f"Parametreler: Arac Hizi = {v_car} m/s, Gercek Ruzgar Hizi = {v_wind} m/s, Aci = {angle_wind_deg} deg"), ln=1)
    pdf.cell(200, 10, txt=tr2en(f"Olcum: Hissedilen Ruzgar Hizi = {app_speed:.2f} m/s, Hissedilen Aci = {app_angle:.2f} deg"), ln=1)
    pdf.ln(5)
    
    pdf.set_font("helvetica", style='B', size=12)
    pdf.cell(200, 10, txt=tr2en("Matematiksel Model:"), ln=1)
    pdf.set_font("helvetica", size=12)
    pdf.multi_cell(0, 10, txt=tr2en("Vektorel Toplam: V_izafi = V_ruzgar - V_arac.\nX bileseni: V_rx - V_ax\nY bileseni: V_ry - V_ay"))
    pdf.ln(5)
    
    pdf.set_font("helvetica", style='B', size=12)
    pdf.cell(200, 10, txt=tr2en("Muhendislik Yorumu:"), ln=1)
    pdf.set_font("helvetica", size=12)
    pdf.multi_cell(0, 10, txt=tr2en("Ruzgar turbinlerinde paller (kanatlar) donerken izafi ruzgar hissederler. Benzer sekilde hareketli bir aractaki ruzgar sensoru, gercek ruzgari degil, aracin hareketinden dolayi sapmis olan gorunur (apparent) ruzgari olcer. Turbin kanat tasariminda bu bagil hiz kullanilir."))
    
    pdf.image("reports/proje3_temp.png", x=15, y=None, w=150)
    pdf.output("reports/Proje3_Rapor.pdf")
    if os.path.exists("reports/proje3_temp.png"):
        os.remove("reports/proje3_temp.png")
    print("Rapor olusturuldu: reports/Proje3_Rapor.pdf")

# Arayuz
fig, ax = plt.subplots(figsize=(6, 6))
plt.subplots_adjust(bottom=0.3)

v_car_init = 20.0
v_wind_init = 15.0
angle_init = 45.0

v_c, v_w, v_a, a_s, a_a = calculate_wind(v_car_init, v_wind_init, angle_init)

q_car = ax.quiver(0, 0, v_c[0], v_c[1], angles='xy', scale_units='xy', scale=1, color='red', label="Arac Hizi")
q_wind = ax.quiver(0, 0, v_w[0], v_w[1], angles='xy', scale_units='xy', scale=1, color='blue', label="Gercek Ruzgar")
q_app = ax.quiver(0, 0, v_a[0], v_a[1], angles='xy', scale_units='xy', scale=1, color='green', label="Izafi Ruzgar")

ax.set_xlim(-50, 50)
ax.set_ylim(-50, 50)
ax.grid()
ax.legend()
ax.set_title("Vektorel Hizlar")

ax_car = plt.axes([0.15, 0.15, 0.65, 0.03])
ax_ang = plt.axes([0.15, 0.1, 0.65, 0.03])
ax_btn = plt.axes([0.85, 0.1, 0.1, 0.08])

slider_car = Slider(ax_car, 'Arac Hizi', 0.0, 40.0, valinit=v_car_init)
slider_ang = Slider(ax_ang, 'Ruzgar Acisi', 0.0, 360.0, valinit=angle_init)
btn_report = Button(ax_btn, 'Rapor Al')

def update(val):
    v_c, v_w, v_a, a_s, a_a = calculate_wind(slider_car.val, v_wind_init, slider_ang.val)
    q_car.set_UVC(v_c[0], v_c[1])
    q_wind.set_UVC(v_w[0], v_w[1])
    q_app.set_UVC(v_a[0], v_a[1])
    fig.canvas.draw_idle()

slider_car.on_changed(update)
slider_ang.on_changed(update)

def on_button_click(event):
    v_c, v_w, v_a, a_s, a_a = calculate_wind(slider_car.val, v_wind_init, slider_ang.val)
    generate_report(slider_car.val, v_wind_init, slider_ang.val, v_a, a_s, a_a)

btn_report.on_clicked(on_button_click)

plt.show()
