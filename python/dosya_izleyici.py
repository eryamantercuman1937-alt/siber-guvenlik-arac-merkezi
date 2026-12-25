import tkinter as tk
from tkinter import scrolledtext, filedialog, messagebox
import hashlib
import os
import json
from datetime import datetime

BASELINE_DOSYASI = "fim_baseline.json"

def sha256_hesapla(dosya_yolu):
    sha256 = hashlib.sha256()
    try:
        with open(dosya_yolu, "rb") as f:
            for parca in iter(lambda: f.read(4096), b""):
                sha256.update(parca)
        return sha256.hexdigest()
    except Exception:
        return None

def klasoru_tara(klasor_yolu):
    veriler = {}
    for kok, _, dosyalar in os.walk(klasor_yolu):
        for dosya in dosyalar:
            tam_yol = os.path.join(kok, dosya)
            # Kendi oluşturduğumuz baseline dosyasını taramaya dahil etme
            if os.path.abspath(tam_yol) == os.path.abspath(BASELINE_DOSYASI):
                continue
            hash_degeri = sha256_hesapla(tam_yol)
            if hash_degeri:
                goreceli_yol = os.path.relpath(tam_yol, klasor_yolu)
                veriler[goreceli_yol] = hash_degeri
    return veriler

def klasor_sec():
    secilen = filedialog.askdirectory(title="İzlenecek Klasörü Seçin")
    if secilen:
        klasor_giris.delete(0, tk.END)
        klasor_giris.insert(0, secilen)

def baseline_olustur():
    klasor = klasor_giris.get().strip()
    if not klasor or not os.path.isdir(klasor):
        messagebox.showerror("Hata", "Lütfen geçerli bir klasör seçin.")
        return

    sonuc_alani.delete(1.0, tk.END)
    zaman = datetime.now().strftime('%H:%M:%S')
    sonuc_alani.insert(tk.END, f"[{zaman}] İlk kayıt (Baseline) oluşturuluyor...\n")
    sonuc_alani.insert(tk.END, f"[*] Klasör: {klasor}\n")
    sonuc_alani.insert(tk.END, "-" * 58 + "\n")

    hash_sozlugu = klasoru_tara(klasor)
    kayit = {
        "klasor": klasor,
        "tarih": datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        "dosyalar": hash_sozlugu
    }

    with open(BASELINE_DOSYASI, "w", encoding="utf-8") as f:
        json.dump(kayit, f, indent=4, ensure_ascii=False)

    sonuc_alani.insert(tk.END, f"[+] Toplam {len(hash_sozlugu)} dosyanın SHA-256 parmak izi kaydedildi.\n")
    sonuc_alani.insert(tk.END, f"[+] Referans dosyası: {BASELINE_DOSYASI}\n")
    durum_etiketi.config(text=f"Durum: Baseline oluşturuldu ({len(hash_sozlugu)} dosya)", fg="#2ecc71")

def butunluk_kontrol():
    if not os.path.exists(BASELINE_DOSYASI):
        messagebox.showwarning("Uyarı", "Önce 'İlk Kayıt (Baseline) Oluştur' butonuna basmalısınız!")
        return

    with open(BASELINE_DOSYASI, "r", encoding="utf-8") as f:
        eski_kayit = json.load(f)

    klasor = eski_kayit["klasor"]
    eski_dosyalar = eski_kayit["dosyalar"]

    if not os.path.isdir(klasor):
        messagebox.showerror("Hata", f"İzlenen klasör bulunamadı veya silinmiş:\n{klasor}")
        return

    sonuc_alani.delete(1.0, tk.END)
    zaman = datetime.now().strftime('%H:%M:%S')
    sonuc_alani.insert(tk.END, f"[{zaman}] Bütünlük kontrolü başlatıldı...\n")
    sonuc_alani.insert(tk.END, f"[*] Klasör: {klasor}\n")
    sonuc_alani.insert(tk.END, "-" * 58 + "\n")

    guncel_dosyalar = klasoru_tara(klasor)

    degisenler = []
    eklenenler = []
    silinenler = []

    for yol, eski_hash in eski_dosyalar.items():
        if yol not in guncel_dosyalar:
            silinenler.append(yol)
        elif guncel_dosyalar[yol] != eski_hash:
            degisenler.append(yol)

    for yol in guncel_dosyalar:
        if yol not in eski_dosyalar:
            eklenenler.append(yol)

    if not degisenler and not eklenenler and not silinenler:
        sonuc_alani.insert(tk.END, "[+] HER ŞEY GÜVENDE: Hiçbir dosyada değişiklik yok.\n")
        durum_etiketi.config(text="Durum: Bütünlük Sağlandı (Değişiklik Yok)", fg="#2ecc71")
    else:
        toplam = len(degisenler) + len(eklenenler) + len(silinenler)
        for d in degisenler:
            sonuc_alani.insert(tk.END, f"[!] DEĞİŞTİRİLDİ : {d}\n")
        for e in eklenenler:
            sonuc_alani.insert(tk.END, f"[+] YENİ EKLENDİ : {e}\n")
        for s in silinenler:
            sonuc_alani.insert(tk.END, f"[-] SİLİNDİ      : {s}\n")
        sonuc_alani.insert(tk.END, "-" * 58 + "\n")
        sonuc_alani.insert(tk.END, f"[!] Toplam {toplam} bütünlük ihlali/değişikliği tespit edildi!\n")
        durum_etiketi.config(text=f"Durum: {toplam} Değişiklik Tespit Edildi!", fg="#e74c3c")

# --- PENCERE TASARIMI ---
pencere = tk.Tk()
pencere.title("Dosya Bütünlüğü İzleme Sistemi (FIM) v1.0")
pencere.geometry("640x510")
pencere.configure(bg="#1e1e1e")

baslik = tk.Label(pencere, text="📂 Dosya Bütünlüğü İzleme Sistemi (FIM)", font=("Arial", 14, "bold"), bg="#1e1e1e", fg="#ffffff")
baslik.pack(pady=12)

klasor_cerceve = tk.Frame(pencere, bg="#1e1e1e")
klasor_cerceve.pack(pady=5)

tk.Label(klasor_cerceve, text="Klasör:", font=("Arial", 10), bg="#1e1e1e", fg="#bdc3c7").pack(side=tk.LEFT, padx=5)
klasor_giris = tk.Entry(klasor_cerceve, width=42, font=("Consolas", 9), bg="#2c2c2c", fg="white", insertbackground="white")
klasor_giris.pack(side=tk.LEFT, padx=5)

sec_butonu = tk.Button(klasor_cerceve, text="Gözat...", font=("Arial", 9, "bold"), bg="#34495e", fg="white", cursor="hand2", command=klasor_sec)
sec_butonu.pack(side=tk.LEFT, padx=5)

buton_cerceve = tk.Frame(pencere, bg="#1e1e1e")
buton_cerceve.pack(pady=10)

baseline_buton = tk.Button(buton_cerceve, text="1. İlk Kayıt (Baseline) Oluştur", font=("Arial", 10, "bold"), bg="#2980b9", fg="white", padx=12, pady=6, cursor="hand2", command=baseline_olustur)
baseline_buton.pack(side=tk.LEFT, padx=6)

kontrol_buton = tk.Button(buton_cerceve, text="2. Bütünlük Kontrolü Yap", font=("Arial", 10, "bold"), bg="#27ae60", fg="white", padx=12, pady=6, cursor="hand2", command=butunluk_kontrol)
kontrol_buton.pack(side=tk.LEFT, padx=6)

durum_etiketi = tk.Label(pencere, text="Durum: Bekleniyor...", font=("Arial", 10), bg="#1e1e1e", fg="#bdc3c7")
durum_etiketi.pack(pady=2)

sonuc_alani = scrolledtext.ScrolledText(pencere, width=72, height=16, bg="#121212", fg="#00ff00", font=("Consolas", 9), insertbackground="white")
sonuc_alani.pack(pady=10, padx=15)

pencere.mainloop()