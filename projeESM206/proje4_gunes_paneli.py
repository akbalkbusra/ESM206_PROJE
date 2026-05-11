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

def simulate(theta_deg, mu, m=10.0, dt=0.01, t_max=5.0):
    theta = math.radians(theta_deg)
    g = 9.81
    
    t_vals = np.arange(0, t_max, dt)
    x_vals = np.zeros_like(t_vals)
    v_vals = np.zeros_like(t_vals)
    e_lost = np.zeros_like(t_vals)
    
    x, v, e = 0.0, 0.0, 0.0
    
    # Eger mg*sin(theta) > mu*mg*cos(theta) ise kayar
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

def generate_report(theta, mu, t_vals, x_vals, v_vals, e_vals, is_sliding):
    if not os.path.exists("reports"):
        os.makedirs("reports")
    
    plt.figure(figsize=(8,4))
    plt.plot(t_vals, v_vals, label="Hiz (m/s)")
    plt.plot(t_vals, x_vals, label="Mesafe (m)")
    plt.title(tr2en("Panel Kayma Hizi ve Mesafesi"))
    plt.xlabel("Zaman (s)")
    plt.legend()
    plt.grid()
    plt.savefig("reports/proje4_temp.png")
    plt.close()

    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("helvetica", style='B', size=16)
    pdf.cell(200, 10, txt=tr2en("Proje 4: Gunes Paneli Tasima Bandi (Kartezyen Kinetik)"), ln=1, align='C')
    pdf.set_font("helvetica", size=12)
    pdf.ln(10)
    
    durum = "Kayiyor" if is_sliding else "Kaymiyor (Statik Dengede)"
    
    pdf.cell(200, 10, txt=tr2en(f"Parametreler: Bant Egimi = {theta} derece, Surtunme Katsayisi = {mu}"), ln=1)
    pdf.cell(200, 10, txt=tr2en(f"Sonuc: {durum}. Toplam Surtunme Kayip Enerjisi = {e_vals[-1]:.2f} J"), ln=1)
    pdf.ln(5)
    
    pdf.set_font("helvetica", style='B', size=12)
    pdf.cell(200, 10, txt=tr2en("Matematiksel Model:"), ln=1)
    pdf.set_font("helvetica", size=12)
    pdf.multi_cell(0, 10, txt=tr2en("Kritik Kayma Sarti: sin(theta) > mu * cos(theta)\nHareket Denklemi: a = g * sin(theta) - mu * g * cos(theta)\nKayip Enerji = Surtunme Kuvveti * Mesafe"))
    pdf.ln(5)
    
    pdf.set_font("helvetica", style='B', size=12)
    pdf.cell(200, 10, txt=tr2en("Muhendislik Yorumu:"), ln=1)
    pdf.set_font("helvetica", size=12)
    pdf.multi_cell(0, 10, txt=tr2en("Gunes panelleri bant uzerinde uretilirken bandin acisi kritik bir degere ulasirsa panel kayar ve zarar gorebilir. Ayrica kayma suresince aciga cikan surtunme kuvveti mekanik enerjiyi isiya donusturerek enerji kaybina (ve muhtemel isinma hasarina) yol acar."))
    
    pdf.image("reports/proje4_temp.png", x=15, y=None, w=180)
    pdf.output("reports/Proje4_Rapor.pdf")
    if os.path.exists("reports/proje4_temp.png"):
        os.remove("reports/proje4_temp.png")
    print("Rapor olusturuldu: reports/Proje4_Rapor.pdf")

# Arayuz
fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(8, 6))
plt.subplots_adjust(bottom=0.3, hspace=0.4)

t_v, x_v, v_v, e_v, is_slid = simulate(20.0, 0.3)
line_x, = ax1.plot(t_v, x_v, lw=2, color='blue', label='Mesafe (m)')
line_v, = ax1.plot(t_v, v_v, lw=2, color='red', label='Hiz (m/s)')
ax1.set_title("Hareket Grafigi")
ax1.legend()
ax1.grid()

line_e, = ax2.plot(t_v, e_v, lw=2, color='orange')
ax2.set_title("Surtunmeden Kaynakli Enerji Kaybi (Joule)")
ax2.grid()

ax_th = plt.axes([0.15, 0.15, 0.65, 0.03])
ax_mu = plt.axes([0.15, 0.1, 0.65, 0.03])
ax_btn = plt.axes([0.85, 0.1, 0.1, 0.08])

slider_th = Slider(ax_th, 'Eğim (derece)', 0.0, 60.0, valinit=20.0)
slider_mu = Slider(ax_mu, 'Surtunme', 0.01, 1.0, valinit=0.3)
btn_report = Button(ax_btn, 'Rapor Al')

def update(val):
    th = slider_th.val
    mu = slider_mu.val
    t_v, x_v, v_v, e_v, is_slid = simulate(th, mu)
    line_x.set_ydata(x_v)
    line_v.set_ydata(v_v)
    line_e.set_ydata(e_v)
    ax1.relim()
    ax1.autoscale_view()
    ax2.relim()
    ax2.autoscale_view()
    fig.canvas.draw_idle()

slider_th.on_changed(update)
slider_mu.on_changed(update)

def on_button_click(event):
    th = slider_th.val
    mu = slider_mu.val
    t_v, x_v, v_v, e_v, is_slid = simulate(th, mu)
    generate_report(th, mu, t_v, x_v, v_v, e_v, is_slid)

btn_report.on_clicked(on_button_click)

plt.show()
