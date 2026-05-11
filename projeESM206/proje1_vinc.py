import numpy as np
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider, Button
from fpdf import FPDF
import os

def tr2en(text):
    rep = {'ğ':'g','Ğ':'G','ü':'u','Ü':'U','ş':'s','Ş':'S','ı':'i','İ':'I','ö':'o','Ö':'O','ç':'c','Ç':'C'}
    for k, v in rep.items():
        text = text.replace(k, v)
    return text

def simulate(m, F_motor, dt=0.01, t_max=10.0):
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
        
        # Euler adimi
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

def generate_report(m, F_motor, t_vals, y_vals, v_vals):
    if not os.path.exists("reports"):
        os.makedirs("reports")
    
    # Rapor icin grafik kaydet
    plt.figure(figsize=(8,4))
    plt.plot(t_vals, v_vals, label="Hiz (m/s)")
    plt.plot(t_vals, y_vals, label="Yukseklik (m)")
    plt.title(tr2en("Hız ve Yükseklik vs Zaman"))
    plt.xlabel("Zaman (s)")
    plt.legend()
    plt.grid()
    plt.savefig("reports/proje1_temp.png")
    plt.close()

    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("helvetica", size=12)
    
    pdf.set_font("helvetica", style='B', size=16)
    pdf.cell(200, 10, txt=tr2en("Proje 1: Elektrikli Vinc (Dogrusal Hareket)"), ln=1, align='C')
    pdf.set_font("helvetica", size=12)
    pdf.ln(10)
    
    pdf.cell(200, 10, txt=tr2en(f"Kullanilan Parametreler: Kutle = {m} kg, Motor Kuvveti = {F_motor} N"), ln=1)
    pdf.ln(5)
    
    pdf.set_font("helvetica", style='B', size=12)
    pdf.cell(200, 10, txt=tr2en("Matematiksel Model:"), ln=1)
    pdf.set_font("helvetica", size=12)
    pdf.multi_cell(0, 10, txt=tr2en("Hareket Denklemi (EOM): m * a = F_motor - m * g\nZaman Adimli Cozum: Euler metodu kullanilmistir. (v_yeni = v + a*dt, y_yeni = y + v*dt)"))
    pdf.ln(5)
    
    pdf.set_font("helvetica", style='B', size=12)
    pdf.cell(200, 10, txt=tr2en("Muhendislik Yorumu:"), ln=1)
    pdf.set_font("helvetica", size=12)
    pdf.multi_cell(0, 10, txt=tr2en("Kutle arttikca ayni motor kuvveti ile elde edilen ivme duser. Eger F_motor < m*g ise yuk kaldirilamaz. Motorun yaptigi is (Enerji) yukseklik ile dogru orantilidir."))
    
    pdf.image("reports/proje1_temp.png", x=15, y=None, w=180)
    pdf.output("reports/Proje1_Rapor.pdf")
    
    if os.path.exists("reports/proje1_temp.png"):
        os.remove("reports/proje1_temp.png")
    print("Rapor olusturuldu: reports/Proje1_Rapor.pdf")

# Arayuz
fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(8, 6))
plt.subplots_adjust(bottom=0.3, hspace=0.4)

t_vals, y_vals, v_vals, work_vals = simulate(100.0, 1200.0)
line_y, = ax1.plot(t_vals, y_vals, lw=2, color='blue', label='Yukseklik (m)')
line_v, = ax1.plot(t_vals, v_vals, lw=2, color='red', label='Hiz (m/s)')
ax1.set_title("Hareket Grafigi")
ax1.legend()
ax1.grid()

line_w, = ax2.plot(t_vals, work_vals, lw=2, color='green')
ax2.set_title("Motorun Yaptigi Is (Joule)")
ax2.grid()

ax_m = plt.axes([0.15, 0.15, 0.65, 0.03])
ax_F = plt.axes([0.15, 0.1, 0.65, 0.03])
ax_btn = plt.axes([0.85, 0.1, 0.1, 0.08])

slider_m = Slider(ax_m, 'Kutle (kg)', 10.0, 500.0, valinit=100.0)
slider_F = Slider(ax_F, 'Kuvvet (N)', 500.0, 5000.0, valinit=1200.0)
btn_report = Button(ax_btn, 'Rapor Al')

def update(val):
    m = slider_m.val
    F = slider_F.val
    t, y, v, w = simulate(m, F)
    line_y.set_ydata(y)
    line_v.set_ydata(v)
    line_w.set_ydata(w)
    ax1.relim()
    ax1.autoscale_view()
    ax2.relim()
    ax2.autoscale_view()
    fig.canvas.draw_idle()

slider_m.on_changed(update)
slider_F.on_changed(update)

def on_button_click(event):
    m = slider_m.val
    F = slider_F.val
    t, y, v, w = simulate(m, F)
    generate_report(m, F, t, y, v)

btn_report.on_clicked(on_button_click)

plt.show()
