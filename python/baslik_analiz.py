import tkinter as tk
from tkinter import scrolledtext, messagebox
import urllib.request
import urllib.error
import ssl
import threading
from datetime import datetime

# Teknik başlıkların herkesin anlayabileceği günlük Türkçe karşılıkları
GUVENLIK_BASLIKLARI = {
    "Strict-Transport-Security": {
        "ad": "Şifreli Bağlantı Zorlaması (HSTS)",
        "aciklama": "Bilgilerinin internet üzerinde şifresiz ve açık şekilde dolaşmasını engeller.",
        "risk": "Biri araya girip yazdığın şifreleri veya mesajları görebilir."
    },
    "Content-Security-Policy": {
        "ad": "Zararlı Kod Kalkanı (CSP)",
        "aciklama": "Sitenin içine dışarıdan gizlice zararlı yazılım veya sahte kod sızmasını önler.",
        "risk": "Siteye sahte reklamlar veya virüslü yönlendirmeler eklenebilir."
    },
    "X-Frame-Options": {
        "ad": "Sahte Tıklama / Kopya Pencere Koruması",
        "aciklama": "Bu sitenin başka bir sahte sitenin içine gizlice gömülmesini engeller.",
        "risk": "Sen normal bir butona bastığını sanırken aslında arkadaki başka bir tuşa bastırılabilirsin."
    },
    "X-Content-Type-Options": {
        "ad": "Sahte Dosya Türü Engeli",
        "aciklama": "Zararlı bir dosyanın kendini resim veya yazı dosyası gibi gizlemesini önler.",
        "risk": "Tarayıcın normal bir dosya sanıp arka planda zararlı bir kod çalıştırabilir."
    },
    "Referrer-Policy": {
        "ad": "Gizlilik ve İz Takibi Koruması",
        "aciklama": "Bu siteden başka bir siteye geçerken geldiğin sayfa bilgisini gizli tutar.",
        "risk": "Tıkladığın diğer siteler, bir önceki sayfada ne yaptığını veya hangi bağlantıda olduğunu görebilir."
    },
    "Permissions-Policy": {
        "ad": "Kamera, Mikrofon ve Konum Kilidi",
        "aciklama": "Sitenin izinsiz olarak cihazının donanımlarına (kamera, mikrofon vb.) erişmesini kısıtlar.",
        "risk": "Cihazındaki kamera, mikrofon veya konum özelliklerinin gereksiz yere kullanılmasına açık kapı bırakır."
    }
}

def web_tara_islemi(url):
    if not url.startswith("http://") and not url.startswith("https://"):
        url = "https://" + url

    zaman = datetime.now().strftime('%H:%M:%S')
    sonuc_alani.delete(1.0, tk.END)
    sonuc_alani.insert(tk.END, f"[{zaman}] İncelenen Site: {url}\n")
    sonuc_alani.insert(tk.END, "=" * 66 + "\n")

    try:
        req = urllib.request.Request(
            url,
            headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) SecurityScanner/2.0'}
        )
        context = ssl.create_default_context()
        with urllib.request.urlopen(req, timeout=8, context=context) as yanit:
            basliklar = {k.lower(): v for k, v in yanit.headers.items()}
            durum_kodu = yanit.status

        sonuc_alani.insert(tk.END, f"[+] Siteye başarıyla ulaşıldı! (Bağlantı Kodu: {durum_kodu})\n\n")
        sonuc_alani.insert(tk.END, "SİTENİN GÜVENLİK KONTROLÜ:\n")
        sonuc_alani.insert(tk.END, "-" * 66 + "\n")

        mevcut_sayisi = 0
        toplam = len(GUVENLIK_BASLIKLARI)

        for baslik, bilgi in GUVENLIK_BASLIKLARI.items():
            kucuk_baslik = baslik.lower()
            if kucuk_baslik in basliklar:
                sonuc_alani.insert(tk.END, f"  [✓] {bilgi['ad']} -> MEVCUT (Güvenli)\n")
                sonuc_alani.insert(tk.END, f"      Ne yapar? {bilgi['aciklama']}\n\n")
                mevcut_sayisi += 1
            else:
                sonuc_alani.insert(tk.END, f"  [✗] {bilgi['ad']} -> EKSİK!\n")
                sonuc_alani.insert(tk.END, f"      Ne risk var? {bilgi['risk']}\n\n")

        # Bilgi gizleme kontrolü
        sonuc_alani.insert(tk.END, "ALTYAPI GİZLİLİĞİ KONTROLÜ:\n")
        sonuc_alani.insert(tk.END, "-" * 66 + "\n")
        bilgi_sizintisi = False
        for gizli in ["server", "x-powered-by"]:
            if gizli in basliklar:
                sonuc_alani.insert(tk.END, f"  [!] DİKKAT: Site hangi altyapıyı kullandığını açık ediyor ({basliklar[gizli]}).\n")
                sonuc_alani.insert(tk.END, f"      Bu bilgi kötü niyetli kişilerin sitenin açıklarını bulmasını kolaylaştırabilir.\n")
                bilgi_sizintisi = True
        if not bilgi_sizintisi:
            sonuc_alani.insert(tk.END, "  [✓] Site kullandığı yazılım/altyapı bilgisini gizlemiş (İyi bir özellik).\n")

        # Puanlama ve Özet Yorum
        puan = int((mevcut_sayisi / toplam) * 100)
        sonuc_alani.insert(tk.END, "\n" + "=" * 66 + "\n")
        sonuc_alani.insert(tk.END, f"GENEL GÜVENLİK PUANI: {puan} / 100  ({toplam} korumadan {mevcut_sayisi} tanesi aktif)\n")
        sonuc_alani.insert(tk.END, "-" * 66 + "\n")

        if puan >= 80:
            sonuc_alani.insert(tk.END, "ÖZET: Bu site temel güvenlik önlemlerinin çoğunu almış görünüyor.\n")
            durum_etiketi.config(text=f"Durum: Güvenlik Seviyesi İYİ ({puan}/100)", fg="#2ecc71")
        elif puan >= 50:
            sonuc_alani.insert(tk.END, "ÖZET: Site orta seviyede korunuyor. Kişisel bilgi girerken dikkatli olunmalı.\n")
            durum_etiketi.config(text=f"Durum: Güvenlik Seviyesi ORTA ({puan}/100)", fg="#f39c12")
        else:
            sonuc_alani.insert(tk.END, "ÖZET: Birçok güvenlik önlemi eksik! Şifre veya kart bilgisi girmeniz önerilmez.\n")
            durum_etiketi.config(text=f"Durum: Güvenlik Seviyesi ZAYIF ({puan}/100)", fg="#e74c3c")

    except urllib.error.HTTPError as e:
        sonuc_alani.insert(tk.END, f"[!] Site isteğimizi reddetti veya hata verdi (Hata Kodu: {e.code}).\n")
        durum_etiketi.config(text=f"Durum: Siteye Erişilemedi ({e.code})", fg="#e74c3c")
    except urllib.error.URLError:
        sonuc_alani.insert(tk.END, "[!] Siteye ulaşılamadı. Adresi doğru yazdığından ve internetinin açık olduğundan emin ol.\n")
        durum_etiketi.config(text="Durum: Bağlantı Başarısız", fg="#e74c3c")
    except Exception as e:
        sonuc_alani.insert(tk.END, f"[!] Beklenmeyen bir hata oluştu: {str(e)}\n")
        durum_etiketi.config(text="Durum: Hata Oluştu", fg="#e74c3c")

    tara_butonu.config(state=tk.NORMAL, text="Siteyi Kontrol Et")

def taramayi_baslat():
    url = url_giris.get().strip()
    if not url:
        messagebox.showerror("Eksik Bilgi", "Lütfen kontrol edilecek bir web sitesi adresi yazın.")
        return
    tara_butonu.config(state=tk.DISABLED, text="Kontrol Ediliyor...")
    durum_etiketi.config(text="Durum: Sitenin güvenlik önlemleri inceleniyor...", fg="#f39c12")
    threading.Thread(target=web_tara_islemi, args=(url,), daemon=True).start()

# --- PENCERE TASARIMI ---
pencere = tk.Tk()
pencere.title("Web Sitesi Güvenlik Kontrolcüsü v2.0")
pencere.geometry("700x560")
pencere.configure(bg="#1e1e1e")

baslik = tk.Label(pencere, text="🌐 Web Sitesi Güvenlik Kontrolcüsü", font=("Arial", 14, "bold"), bg="#1e1e1e", fg="#ffffff")
baslik.pack(pady=10)

alt_baslik = tk.Label(pencere, text="Merak ettiğin bir sitenin seni ne kadar koruduğunu tek tıkla öğren", font=("Arial", 9), bg="#1e1e1e", fg="#bdc3c7")
alt_baslik.pack(pady=(0, 8))

giris_cerceve = tk.Frame(pencere, bg="#1e1e1e")
giris_cerceve.pack(pady=5)

tk.Label(giris_cerceve, text="Site Adresi:", font=("Arial", 10), bg="#1e1e1e", fg="#bdc3c7").pack(side=tk.LEFT, padx=5)
url_giris = tk.Entry(giris_cerceve, width=34, font=("Consolas", 10), bg="#2c2c2c", fg="white", insertbackground="white")
url_giris.insert(0, "github.com")
url_giris.pack(side=tk.LEFT, padx=5)

tara_butonu = tk.Button(pencere, text="Siteyi Kontrol Et", font=("Arial", 11, "bold"), bg="#e67e22", fg="white", padx=22, pady=7, cursor="hand2", command=taramayi_baslat)
tara_butonu.pack(pady=10)

durum_etiketi = tk.Label(pencere, text="Durum: Kontrol bekleniyor...", font=("Arial", 10), bg="#1e1e1e", fg="#bdc3c7")
durum_etiketi.pack(pady=2)

sonuc_alani = scrolledtext.ScrolledText(pencere, width=82, height=19, bg="#121212", fg="#00ff00", font=("Consolas", 9), insertbackground="white")
sonuc_alani.pack(pady=10, padx=15)

pencere.mainloop()