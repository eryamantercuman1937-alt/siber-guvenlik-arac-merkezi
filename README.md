# 🛡️ Siber Güvenlik Araç Merkezi (Offline-First)

Yerel sistem ve ağ güvenliği analizlerini tek bir masaüstü arayüzünde toplayan, Python (`tkinter`) tabanlı kontrol paneli.

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=flat&logo=python&logoColor=white)
![Platform](https://img.shields.io/badge/Platform-Windows-0078D6?style=flat&logo=windows&logoColor=white)
![Mode](https://img.shields.io/badge/Mode-Offline--First-success?style=flat)

## 📸 Uygulama Ekran Görüntüsü
<img width="1917" height="1016" alt="676" src="https://github.com/user-attachments/assets/4270d536-da39-4582-866a-c6b98afa20b7" />
<img width="1917" height="1013" alt="Ekran görüntüsü 2026-12-26 120247" src="https://github.com/user-attachments/assets/3861a4b5-0f2b-4473-9750-b93a8b1ea99d" />
<img width="1917" height="1022" alt="Ekran görüntüsü 2026-12-26 120319" src="https://github.com/user-attachments/assets/b3a755b0-4877-489b-b1ea-3768d8bc1278" />


## 🧰 İçerdiği Araçlar

* **Keylogger Tespit Aracı:** Çalışan süreçleri ve Windows başlangıç kayıtlarını analiz eder.
* **Port Tarayıcı:** Belirlenen ağ ve IP aralıklarındaki açık portları kontrol eder.
* **Parola Gücü Denetleyici:** Parola kurallarını ve yaygın parola listelerini test eder.
* **Dosya Bütünlük İzleyici (FIM):** SHA-256 hash değerleri üzerinden dosya değişikliklerini takip eder.
* **Web Başlık Analizcisi:** HTTP yanıt başlıklarını (CSP, HSTS, X-Frame-Options) inceler.

## 🚀 Kurulum ve Çalıştırma

1. Sağ üstteki yeşil **Code** butonundan **Download ZIP** seçeneği ile projeyi indirin.
2. İndirdiğiniz ZIP dosyasına sağ tıklayıp **"Tümünü Ayıkla..."** diyerek normal bir klasöre çıkarın.
3. Çıkan klasörü VS Code veya terminal ile açıp sırayla şu komutları çalıştırın:

```powershell
cd python
py -m pip install psutil
py siber_panel.py```
(Not: Bilgisayarınızda py komutu çalışmazsa yerine python yazıp deneyin.)

⚠️ Önemli Notlar
Dosyaları tek tek indirmeyin; tüm modüllerin aynı klasörde bulunması gerekir.

Programı doğrudan ZIP dosyasının içinden çalıştırmayın, aksi takdirde araçlar bulunamaz ve "No such file or directory" hatası alırsınız.

Python kurulu değilse python.org adresinden indirebilirsiniz (kurulum sırasında "Add Python to PATH" kutucuğunu işaretlemeyi unutmayın).

💬 Geri Bildirim
Projeyi inceleyip denedikten sonra fikirlerinizi, eksik gördüğünüz veya geliştirilebileceğini düşündüğünüz noktaları paylaşabilirsiniz.
