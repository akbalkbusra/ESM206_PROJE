import os
import proje1_vinc
import proje2_baraj
import proje3_ruzgar
import proje4_gunes_paneli
import proje5_santrifuj

print("Raporlar uretiliyor...")

# Proje 1
t, y, v, w = proje1_vinc.simulate(100.0, 1200.0)
proje1_vinc.generate_report(100.0, 1200.0, t, y, v)

# Proje 2
t_v, x_v, y_v, vel_v = proje2_baraj.simulate(20.0, 30.0)
proje2_baraj.generate_report(20.0, 30.0, t_v, x_v, y_v, vel_v)

# Proje 3
v_c, v_w, v_a, a_s, a_a = proje3_ruzgar.calculate_wind(20.0, 15.0, 45.0)
proje3_ruzgar.generate_report(20.0, 15.0, 45.0, v_a, a_s, a_a)

# Proje 4
t_v, x_v, v_v, e_v, is_slid = proje4_gunes_paneli.simulate(20.0, 0.3)
proje4_gunes_paneli.generate_report(20.0, 0.3, t_v, x_v, v_v, e_v, is_slid)

# Proje 5
t_v, phi_v, an_v = proje5_santrifuj.simulate(5.0, 2.0)
proje5_santrifuj.generate_report(5.0, 2.0, t_v, phi_v, an_v)

print("Tum raporlar reports/ klasorune uretildi!")
