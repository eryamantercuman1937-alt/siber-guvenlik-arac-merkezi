import tkinter as tk
from tkinter import scrolledtext, messagebox
import hashlib
import urllib.request
import urllib.error
import math
import re
import threading
import secrets
import string

def parola_entropi_hesapla(parola):
    havuz = 0
    if re.search(r'[a-z]', parola): havuz += 26
    if re.search(r'[A-Z]', parola): havuz += 26
    if re.search(r'[0-9]', parola): havuz += 10
    if re.search(r'[^a-zA-Z0-9]', parola): havuz += 32

    if havuz == 0:
        return 0.0
    return len(parola) * math.log2(havuz)

def kirilma_suresi_tahmin(entropi):
    kombinasyon = 2 ** entropi
    saniye = kombinasyon / (10 ** 10)

    if saniye < 1: return "1 saniyeden kısa (Anında kırılır!)"
    elif saniye < 60: return f"{int(saniye)} saniye"
    elif saniye < 3600: return f"{int(saniye // 60)} dakika"
    elif saniye < 86400: return f"{int(saniye // 3600)} saat"
    elif saniye < 31536000: return f"{int(saniye // 86400)} gün"
    else:
        yil = saniye / 31536000
        if yil > 1000000:
            return "Milyonlarca yıl (Çok Güçlü)"
        return f"{int(yil)} yıl"

def guclu_parola_uret(uzunluk=16):
    # En az 1 büyük, 1 küçük, 1 rakam ve 1 özel karakter garanti altına alınır
    karakterler = [
        secrets.choice(string.ascii_lowercase),
        secrets.choice(string.ascii_uppercase),
        secrets.choice(string.digits),
        secrets.choice("!@#$%^&*_-+=")
    ]
    tum_havuz = string.ascii_letters + string.digits + "!@#$%^&*_-+="
    karakterler += [secrets.choice(tum_havuz) for _ in range(uzunluk - 4)]
    secrets.SystemRandom().shuffle(karakterler)
    return "".join(karakterler)

def passphrase_uret():
    # Akılda kalıcı ama kırılması imkansıza yakın karma kelime formülü (Türkçe karaktersiz)
    kelimeler = [
        "Kalkan", "Kartal", "Siber", "Bulut", "Yildiz", "Firtina",
        "Kuzey", "Deniz", "Gunes", "Zirve", "Poyraz", "Atmaca",
        "Kapi", "Sifre", "Kale", "Mavi", "Gece", "Bora"
    ]
    semboller = ["!", "#", "*", "_", "-", "@"]
    k1 = secrets.choice(kelimeler)
    k2 = secrets.choice(kelimeler)
    while k2 == k1:
        k2 = secrets.choice(kelimeler)
    sayi = secrets.randbelow(900) + 100
    sembol = secrets.choice(semboller)
    return f"{k1}{sembol}{k2}{sayi}{secrets.choice(semboller)}"

def sizinti_kontrol_api(parola):
    sha1 = hashlib.sha1(parola.encode('utf-8')).hexdigest().upper()
    ilk_5, kalan = sha1[:5], sha1[5:]

    url = f"https://api.pwnedpasswords.com/range/{ilk_5}"
    req = urllib.request.Request(url, headers={'User-Agent': 'SiberGuvenlikOgrenciProjesi'})

    try:
        with urllib.request.urlopen(req, timeout=5) as yanit:
            veri = yanit.read().decode('utf-8')
            for satir in veri.splitlines():
                h, adet = satir.split(':')
                if h == kalan:
                    return int(adet), None
        return 0, None
    except urllib.error.URLError as e:
        return None, f"İnternet/API bağlantı hatası: {e.reason}"
    except Exception as e:
        return None, f"Beklenmeyen hata: {str(e)}"

def onerileri_yazdir():
    sonuc_alani.insert(tk.END, "\n" + "=" * 58 + "\n")
    sonuc_alani.insert(tk.END, "[★] SENİN İÇİN GÜÇLÜ PAROLA ÖNERİLERİ (Güvenli - CSPRNG):\n")
    sonuc_alani.insert(tk.END, "-" * 58 + "\n")
    oneri_1 = guclu_parola_uret(16)
    oneri_2 = guclu_parola_uret(20)
    oneri_3 = passphrase_uret()

    sonuc_alani.insert(tk.END, f"  1) Rastgele (16 hane) : {oneri_1}\n")
    sonuc_alani.insert(tk.END, f"  2) Ultra    (20 hane) : {oneri_2}\n")
    sonuc_alani.insert(tk.END, f"  3) Akılda Kalıcı      : {oneri_3}\n")
    sonuc_alani.insert(tk.END, "=" * 58 + "\n")
    sonuc_alani.see(tk.END)

    # İlk öneriyi kolay kopyalanması için alttaki kutuya yerleştir
    oneri_kutu.config(state=tk.NORMAL)
    oneri_kutu.delete(0, tk.END)
    oneri_kutu.insert(0, oneri_1)
    oneri_kutu.config(state="readonly")

def analiz_islemi(parola):
    sonuc_alani.delete(1.0, tk.END)
    sonuc_alani.insert(tk.END, "[*] Parola güvenlik analizi başlatıldı...\n")
    sonuc_alani.insert(tk.END, "-" * 58 + "\n")

    uzunluk = len(parola)
    k_harf = bool(re.search(r'[a-z]', parola))
    b_harf = bool(re.search(r'[A-Z]', parola))
    rakam = bool(re.search(r'[0-9]', parola))
    ozel = bool(re.search(r'[^a-zA-Z0-9]', parola))

    sonuc_alani.insert(tk.END, f"[1] Uzunluk         : {uzunluk} karakter {'(İyi)' if uzunluk >= 12 else '(Kısa - En az 12 önerilir)'}\n")
    sonuc_alani.insert(tk.END, f"[2] Küçük Harf      : {'Var ✓' if k_harf else 'Yok ✗'}\n")
    sonuc_alani.insert(tk.END, f"[3] Büyük Harf      : {'Var ✓' if b_harf else 'Yok ✗'}\n")
    sonuc_alani.insert(tk.END, f"[4] Rakam           : {'Var ✓' if rakam else 'Yok ✗'}\n")
    sonuc_alani.insert(tk.END, f"[5] Özel Karakter   : {'Var ✓' if ozel else 'Yok ✗'}\n\n")

    entropi = parola_entropi_hesapla(parola)
    sure = kirilma_suresi_tahmin(entropi)
    sonuc_alani.insert(tk.END, f"[*] Entropi Değeri  : {entropi:.2f} bit\n")
    sonuc_alani.insert(tk.END, f"[*] Kırılma Süresi  : {sure}\n")
    sonuc_alani.insert(tk.END, "-" * 58 + "\n")

    sonuc_alani.insert(tk.END, "[*] Sızıntı veritabanı (k-Anonymity) sorgulanıyor...\n")
    sonuc_alani.see(tk.END)

    adet, hata = sizinti_kontrol_api(parola)
    zayif_mi = (entropi < 60 or uzunluk < 12 or not (k_harf and b_harf and rakam and ozel))

    if hata:
        sonuc_alani.insert(tk.END, f"[!] Uyarı: {hata}\n")
        durum_etiketi.config(text="Durum: Yerel analiz tamam (API hatası)", fg="#f39c12")
        if zayif_mi:
            onerileri_yazdir()
    elif adet > 0:
        sonuc_alani.insert(tk.END, f"[!] TEHLİKE: Bu parola gerçek veri sızıntılarında\n")
        sonuc_alani.insert(tk.END, f"    tam {adet:,} kez yer almış! ASLA kullanmayın.\n")
        durum_etiketi.config(text="Durum: Parola Sızıntıda Bulundu! Önerilere bakın.", fg="#e74c3c")
        onerileri_yazdir()
    else:
        sonuc_alani.insert(tk.END, "[+] GÜVENLİ: Bu parola bilinen sızıntılarda bulunamadı.\n")
        if not zayif_mi:
            durum_etiketi.config(text="Durum: Güçlü ve Güvenli Parola!", fg="#2ecc71")
        else:
            durum_etiketi.config(text="Durum: Sızıntıda yok ama daha güçlü olabilir", fg="#f39c12")
            onerileri_yazdir()

    analiz_butonu.config(state=tk.NORMAL, text="Analiz Et")

def analizi_baslat():
    parola = parola_giris.get()
    if not parola:
        messagebox.showerror("Hata", "Lütfen analiz edilecek bir parola girin.")
        return
    analiz_butonu.config(state=tk.DISABLED, text="Analiz Ediliyor...")
    durum_etiketi.config(text="Durum: Sorgulanıyor...", fg="#f39c12")
    threading.Thread(target=analiz_islemi, args=(parola,), daemon=True).start()

def sadece_oneri_uret():
    sonuc_alani.delete(1.0, tk.END)
    onerileri_yazdir()
    durum_etiketi.config(text="Durum: Yeni güçlü öneriler üretildi!", fg="#3498db")

def oneriyi_kopyala():
    deger = oneri_kutu.get()
    if deger:
        pencere.clipboard_clear()
        pencere.clipboard_append(deger)
        messagebox.showinfo("Kopyalandı", "Önerilen parola panoya kopyalandı!")

def goster_gizle():
    if goster_degisken.get():
        parola_giris.config(show="")
    else:
        parola_giris.config(show="*")

# --- PENCERE TASARIMI ---
pencere = tk.Tk()
pencere.title("Parola Gücü, Sızıntı Analizörü ve Üretici v2.0")
pencere.geometry("640x560")
pencere.configure(bg="#1e1e1e")

baslik = tk.Label(pencere, text="🔐 Parola Gücü, Sızıntı Analizörü ve Üretici", font=("Arial", 14, "bold"), bg="#1e1e1e", fg="#ffffff")
baslik.pack(pady=10)

giris_cerceve = tk.Frame(pencere, bg="#1e1e1e")
giris_cerceve.pack(pady=5)

tk.Label(giris_cerceve, text="Test Edilecek Parola:", font=("Arial", 10), bg="#1e1e1e", fg="#bdc3c7").pack(side=tk.LEFT, padx=5)
parola_giris = tk.Entry(giris_cerceve, width=28, font=("Consolas", 11), bg="#2c2c2c", fg="white", insertbackground="white", show="*")
parola_giris.pack(side=tk.LEFT, padx=5)

goster_degisken = tk.BooleanVar()
goster_kutu = tk.Checkbutton(pencere, text="Parolayı Göster", variable=goster_degisken, command=goster_gizle, bg="#1e1e1e", fg="#bdc3c7", selectcolor="#2c2c2c", activebackground="#1e1e1e", activeforeground="white")
goster_kutu.pack(pady=2)

buton_cerceve = tk.Frame(pencere, bg="#1e1e1e")
buton_cerceve.pack(pady=8)

analiz_butonu = tk.Button(buton_cerceve, text="Analiz Et", font=("Arial", 11, "bold"), bg="#8e44ad", fg="white", padx=20, pady=6, cursor="hand2", command=analizi_baslat)
analiz_butonu.pack(side=tk.LEFT, padx=6)

uret_butonu = tk.Button(buton_cerceve, text="Güçlü Parola Öner", font=("Arial", 11, "bold"), bg="#2980b9", fg="white", padx=16, pady=6, cursor="hand2", command=sadece_oneri_uret)
uret_butonu.pack(side=tk.LEFT, padx=6)

durum_etiketi = tk.Label(pencere, text="Durum: Bekleniyor...", font=("Arial", 10), bg="#1e1e1e", fg="#bdc3c7")
durum_etiketi.pack(pady=2)

sonuc_alani = scrolledtext.ScrolledText(pencere, width=72, height=16, bg="#121212", fg="#00ff00", font=("Consolas", 9), insertbackground="white")
sonuc_alani.pack(pady=8, padx=15)

# Hızlı Kopyalama Çubuğu
kopya_cerceve = tk.Frame(pencere, bg="#1e1e1e")
kopya_cerceve.pack(pady=5)

tk.Label(kopya_cerceve, text="Öneri:", font=("Arial", 9), bg="#1e1e1e", fg="#bdc3c7").pack(side=tk.LEFT, padx=4)
oneri_kutu = tk.Entry(kopya_cerceve, width=26, font=("Consolas", 10), bg="#2c2c2c", fg="#2ecc71", readonlybackground="#2c2c2c", state="readonly")
oneri_kutu.pack(side=tk.LEFT, padx=4)

kopya_buton = tk.Button(kopya_cerceve, text="Kopyala", font=("Arial", 9, "bold"), bg="#27ae60", fg="white", padx=10, cursor="hand2", command=oneriyi_kopyala)
kopya_buton.pack(side=tk.LEFT, padx=4)

pencere.mainloop()