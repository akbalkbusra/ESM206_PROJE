# ESM206 Mühendislik Mekaniği-II: Simülasyon Projeleri

Bu repository, ESM206 Mühendislik Mekaniği-II dersi kapsamındaki 5 farklı benzetim (simülasyon) çalışmasını içermektedir. Projelerin tamamı Python dilinde, `numpy` ve `matplotlib` kütüphaneleri kullanılarak matematiksel (Euler zaman adımlı) yöntemlerle modellenmiştir.

## Kurulum ve Gereksinimler

Bilgisayarınızda Python yüklü olmalıdır. Ardından aşağıdaki kütüphaneleri kurmalısınız:
```bash
pip install numpy matplotlib fpdf2
```

## Projeleri Çalıştırma

Her bir proje ayrı bir Python dosyası olarak tasarlanmıştır. Grafikler üzerinden parametreleri (kütle, hız, açı vb.) anlık olarak değiştirebilirsiniz.

Aşağıdaki komutları terminal (veya Komut İstemcisi) üzerinden çalıştırarak simülasyonları başlatabilirsiniz:

1. **Elektrikli Vinç (Doğrusal Hareket):**  
   `python proje1_vinc.py`
2. **Baraj Kapağı (Eğik Atış):**  
   `python proje2_baraj.py`
3. **Hareketli Araç Üstü Rüzgar (İzafi Hareket):**  
   `python proje3_ruzgar.py`
4. **Güneş Paneli Taşıma Bandı (Kartezyen Kinetik):**  
   `python proje4_gunes_paneli.py`
5. **Santrifüj Regülatör (Polar Kinetik):**  
   `python proje5_santrifuj.py`

## Rapor Üretimi

Arayüzlerde bulunan **"Rapor Al"** butonuna tıklayarak o anki parametrelerle otomatik PDF raporu oluşturabilirsiniz. Raporlar otomatik olarak `reports/` klasörüne kaydedilir.

Dilerseniz aşağıdaki komutu çalıştırarak **tüm projelerin raporlarını tek seferde** ürettirebilirsiniz:
```bash
python generate_all_reports.py
```
Bu komut, her bir projenin varsayılan değerlerini kullanarak PDF raporlarını ve grafikleri oluşturacaktır.
## Docker ile Çalıştırma

1. Docker Desktop uygulamasını açın.
2. Terminalde proje klasörüne girin.
3. Aşağıdaki komutu çalıştırın:

docker compose up

4. Tarayıcıdan aşağıdaki adres açılır:

http://localhost:3000