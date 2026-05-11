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

def simulate(omega, m_fly, M_sleeve=5.0, L=1.0, dt=0.01, t_max=10.0):
    t_vals = np.arange(0, t_max, dt)
    phi_vals = np.zeros_like(t_vals)
    an_vals = np.zeros_like(t_vals)
    
    g = 9.81
    c = 2.0 # Sonumleme
    
    phi, phi_dot = 0.01, 0.0 # Hafif baslangic acisi (tekillikten kacmak icin)
    
    for i in range(len(t_vals)):
        phi_vals[i] = phi
        r = L * math.sin(phi)
        an_vals[i] = r * (omega**2) # Normal ivme (m/s^2)
        
        # Euler adimi
        # m_fly * L^2 * phi_ddot = T_merkezkac - T_yercekimi - sonum
        term_g = (g / L) * ((M_sleeve + m_fly) / m_fly)
        phi_ddot = (omega**2) * math.sin(phi) * math.cos(phi) - term_g * math.sin(phi) - c * phi_dot
        
        phi_dot_new = phi_dot + phi_ddot * dt
        phi_new = phi + phi_dot * dt
        
        # Alt ve ust sinirlar
        if phi_new < 0:
            phi_new = 0.0
            phi_dot_new = 0.0
        if phi_new > math.pi/2 - 0.01:
            phi_new = math.pi/2 - 0.01
            phi_dot_new = 0.0
            
        phi, phi_dot = phi_new, phi_dot_new
        
    return t_vals, phi_vals, an_vals

def generate_report(omega, m_fly, t_vals, phi_vals, an_vals):
    if not os.path.exists("reports"):
        os.makedirs("reports")
    
    plt.figure(figsize=(8,4))
    plt.plot(t_vals, [math.degrees(p) for p in phi_vals], label="Aci (derece)")
    plt.title(tr2en("Regulator Kol Acisi vs Zaman"))
    plt.xlabel("Zaman (s)")
    plt.ylabel("Aci (deg)")
    plt.legend()
    plt.grid()
    plt.savefig("reports/proje5_temp.png")
    plt.close()

    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("helvetica", style='B', size=16)
    pdf.cell(200, 10, txt=tr2en("Proje 5: Santrifuj Regulator (n-t ve Polar Kinetik)"), ln=1, align='C')
    pdf.set_font("helvetica", size=12)
    pdf.ln(10)
    
    pdf.cell(200, 10, txt=tr2en(f"Parametreler: Acisal Hiz (w) = {omega} rad/s, Flyball Kutlesi = {m_fly} kg"), ln=1)
    son_aci = math.degrees(phi_vals[-1])
    pdf.cell(200, 10, txt=tr2en(f"Denge Durumu: Ulasilan Aci = {son_aci:.1f} derece, Normal Ivme = {an_vals[-1]:.2f} m/s^2"), ln=1)
    pdf.ln(5)
    
    pdf.set_font("helvetica", style='B', size=12)
    pdf.cell(200, 10, txt=tr2en("Matematiksel Model:"), ln=1)
    pdf.set_font("helvetica", size=12)
    pdf.multi_cell(0, 10, txt=tr2en("Hareket Denklemi (phi icin):\nphi_ddot = w^2 * sin(phi)*cos(phi) - (g/L)*((M+m)/m)*sin(phi) - c*phi_dot\nNormal Ivme: an = r * w^2"))
    pdf.ln(5)
    
    pdf.set_font("helvetica", style='B', size=12)
    pdf.cell(200, 10, txt=tr2en("Muhendislik Yorumu:"), ln=1)
    pdf.set_font("helvetica", size=12)
    pdf.multi_cell(0, 10, txt=tr2en("Buhar makinelerinde veya turbinlerde sistemin asiri hizlanmasini onlemek icin kullanilir. Acisal hiz arttikca merkezkac kuvvet kitleleri disa savurur (aci artar), bu mekanik hareket valfleri kapatarak hizi dusurur. Kutle m artirilirsa yercekimi/yay bileseni degisir ve farkli denge acilarina ulasilir."))
    
    pdf.image("reports/proje5_temp.png", x=15, y=None, w=180)
    pdf.output("reports/Proje5_Rapor.pdf")
    if os.path.exists("reports/proje5_temp.png"):
        os.remove("reports/proje5_temp.png")
    print("Rapor olusturuldu: reports/Proje5_Rapor.pdf")

# Arayuz
fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(8, 6))
plt.subplots_adjust(bottom=0.3, hspace=0.4)

omega_init = 5.0
m_init = 2.0

t_v, phi_v, an_v = simulate(omega_init, m_init)
line_phi, = ax1.plot(t_v, [math.degrees(p) for p in phi_v], lw=2, color='blue', label='Aci (deg)')
ax1.set_title("Regulator Acisi (Zamana Bagli Dengeye Gidis)")
ax1.legend()
ax1.grid()

line_an, = ax2.plot(t_v, an_v, lw=2, color='purple')
ax2.set_title("Kutlelerin Normal Ivmesi (m/s^2)")
ax2.grid()

ax_w = plt.axes([0.15, 0.15, 0.65, 0.03])
ax_m = plt.axes([0.15, 0.1, 0.65, 0.03])
ax_btn = plt.axes([0.85, 0.1, 0.1, 0.08])

slider_w = Slider(ax_w, 'Acisal Hiz (rad/s)', 1.0, 15.0, valinit=omega_init)
slider_m = Slider(ax_m, 'Kutle (kg)', 0.5, 10.0, valinit=m_init)
btn_report = Button(ax_btn, 'Rapor Al')

def update(val):
    w = slider_w.val
    m = slider_m.val
    t_v, phi_v, an_v = simulate(w, m)
    line_phi.set_ydata([math.degrees(p) for p in phi_v])
    line_an.set_ydata(an_v)
    ax1.relim()
    ax1.autoscale_view()
    ax2.relim()
    ax2.autoscale_view()
    fig.canvas.draw_idle()

slider_w.on_changed(update)
slider_m.on_changed(update)

def on_button_click(event):
    w = slider_w.val
    m = slider_m.val
    t_v, phi_v, an_v = simulate(w, m)
    generate_report(w, m, t_v, phi_v, an_v)

btn_report.on_clicked(on_button_click)

plt.show()
