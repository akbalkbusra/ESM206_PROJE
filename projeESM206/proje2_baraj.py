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

def simulate(v0, theta_deg, dt=0.01):
    theta = math.radians(theta_deg)
    g = 9.81
    
    # Baslangic degerleri
    x, y = 0.0, 10.0 # Kapak 10 metre yukseklikte olsun
    vx = v0 * math.cos(theta)
    vy = v0 * math.sin(theta)
    
    x_vals, y_vals = [x], [y]
    v_vals = [math.sqrt(vx**2 + vy**2)]
    t_vals = [0.0]
    t = 0.0
    
    # Turbin 0 metrede olsun
    while y >= 0:
        # Euler adimi (Hava surtunmesiz)
        vy_new = vy - g * dt
        x_new = x + vx * dt
        y_new = y + vy * dt
        
        t += dt
        vx = vx
        vy = vy_new
        x = x_new
        y = y_new
        
        x_vals.append(x)
        y_vals.append(y)
        v_vals.append(math.sqrt(vx**2 + vy**2))
        t_vals.append(t)
        
    return np.array(t_vals), np.array(x_vals), np.array(y_vals), np.array(v_vals)

def generate_report(v0, theta, t_vals, x_vals, y_vals, v_vals):
    if not os.path.exists("reports"):
        os.makedirs("reports")
    
    plt.figure(figsize=(8,4))
    plt.plot(x_vals, y_vals, label="Su Yörüngesi", color='blue')
    plt.title(tr2en("Suyun Yorungesi (x-y duzlemi)"))
    plt.xlabel("X Mesafesi (m)")
    plt.ylabel("Y Yuksekligi (m)")
    plt.legend()
    plt.grid()
    plt.savefig("reports/proje2_temp.png")
    plt.close()

    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("helvetica", style='B', size=16)
    pdf.cell(200, 10, txt=tr2en("Proje 2: Baraj Kapagi Su Jeti (Egik Atis)"), ln=1, align='C')
    pdf.set_font("helvetica", size=12)
    pdf.ln(10)
    
    v_carpma = v_vals[-1]
    pdf.cell(200, 10, txt=tr2en(f"Kullanilan Parametreler: Cikis Hizi = {v0:.2f} m/s, Aci = {theta:.1f} derece"), ln=1)
    pdf.cell(200, 10, txt=tr2en(f"Sonuclar: Turbine Carpma Hizi = {v_carpma:.2f} m/s, Ucus Suresi = {t_vals[-1]:.2f} s"), ln=1)
    pdf.ln(5)
    
    pdf.set_font("helvetica", style='B', size=12)
    pdf.cell(200, 10, txt=tr2en("Matematiksel Model:"), ln=1)
    pdf.set_font("helvetica", size=12)
    pdf.multi_cell(0, 10, txt=tr2en("Kinematik Egik Atis Denklemleri:\nvx = v0*cos(theta), vy = vy - g*dt\nx = x + vx*dt, y = y + vy*dt\nTurbine varis sarti: y=0"))
    pdf.ln(5)
    
    pdf.set_font("helvetica", style='B', size=12)
    pdf.cell(200, 10, txt=tr2en("Muhendislik Yorumu:"), ln=1)
    pdf.set_font("helvetica", size=12)
    pdf.multi_cell(0, 10, txt=tr2en("Barajdaki suyun potansiyel enerjisi, kapaktan cikarken kinetik enerjiye donusur. Suyun atis acisi, suyun turbine dusme mesafesini belirler. Carpma anindaki kinetik enerji, baslangic kinetik ve potansiyel enerjilerin toplamina esittir (surtunme yoksa)."))
    
    pdf.image("reports/proje2_temp.png", x=15, y=None, w=180)
    pdf.output("reports/Proje2_Rapor.pdf")
    if os.path.exists("reports/proje2_temp.png"):
        os.remove("reports/proje2_temp.png")
    print("Rapor olusturuldu: reports/Proje2_Rapor.pdf")

# Arayuz
fig, ax = plt.subplots(figsize=(8, 6))
plt.subplots_adjust(bottom=0.3)

t_v, x_v, y_v, vel_v = simulate(20.0, 30.0)
line, = ax.plot(x_v, y_v, lw=2, color='blue', label='Su Yorungesi')
ax.set_title("Baraj Kapagi Su Jeti")
ax.set_xlabel("Mesafe (m)")
ax.set_ylabel("Yukseklik (m)")
ax.legend()
ax.grid()

ax_v = plt.axes([0.15, 0.15, 0.65, 0.03])
ax_theta = plt.axes([0.15, 0.1, 0.65, 0.03])
ax_btn = plt.axes([0.85, 0.1, 0.1, 0.08])

slider_v = Slider(ax_v, 'Cikis Hizi (m/s)', 5.0, 50.0, valinit=20.0)
slider_theta = Slider(ax_theta, 'Aci (derece)', -30.0, 60.0, valinit=30.0)
btn_report = Button(ax_btn, 'Rapor Al')

def update(val):
    v0 = slider_v.val
    theta = slider_theta.val
    t_v, x_v, y_v, vel_v = simulate(v0, theta)
    line.set_xdata(x_v)
    line.set_ydata(y_v)
    ax.set_xlim(0, max(x_v)*1.1 + 1)
    ax.set_ylim(0, max(y_v)*1.1 + 1)
    fig.canvas.draw_idle()

slider_v.on_changed(update)
slider_theta.on_changed(update)

def on_button_click(event):
    v0 = slider_v.val
    theta = slider_theta.val
    t_v, x_v, y_v, vel_v = simulate(v0, theta)
    generate_report(v0, theta, t_v, x_v, y_v, vel_v)

btn_report.on_clicked(on_button_click)

plt.show()
