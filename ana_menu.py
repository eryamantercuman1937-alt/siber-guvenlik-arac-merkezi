import tkinter as tk
from tkinter import messagebox
import subprocess
import sys
import os

# Bu dosyanın bulunduğu klasörün yolu (diğer 5 dosya da burada olmalı)
KLASOR_YOLU = os.path.dirname(os.path.abspath(__file__))

def uygulama_baslat(dosya_adi):
    tam_yol = os.path.join(KLASOR_YOLU, dosya_adi)
    
    if not os.path.exists(tam_yol):
        messagebox.showerror(
            "Dosya Bulunamadı",
            f"'{dosya_adi}' dosyası bu klasörde bulunamadı!\n\n"
            f"Lütfen dosya adının doğru olduğundan ve ana_menu.py ile aynı klasörde durduğundan emin ol."
        )
        return

    try:
        # Mevcut Python yorumlayıcısını kullanarak ilgili uygulamayı ayrı bir pencerede aç
        subprocess.Popen([sys.executable, tam_yol], cwd=KLASOR_YOLU)
    except Exception as e:
        messagebox.showerror("Başlatma Hatası", f"Uygulama açılamadı:\n{e}")

# --- PENCERE TASARIMI ---
pencere = tk.Tk()
pencere.title("Siber Güvenlik Araç Kutusu v1.0")
pencere.geometry("460x500")
pencere.configure(bg="#1e1e1e")
pencere.resizable(False, False)

baslik = tk.Label(
    pencere,
    text="🛡️ Siber Güvenlik Araç Kutusu",
    font=("Arial", 16, "bold"),
    bg="#1e1e1e",
    fg="#ffffff"
)
baslik.pack(pady=(22, 5))

alt_baslik = tk.Label(
    pencere,
    text="Çalıştırmak istediğin aracı aşağıdan seç",
    font=("Arial", 10),
    bg="#1e1e1e",
    fg="#bdc3c7"
)
alt_baslik.pack(pady=(0, 18))

# Buton listesi: (Ekranda görünen yazı, Arka plan rengi, Çalıştırılacak dosya adı)
araclar = [
    ("1. Keylogger Tespit ve Analiz Sistemi", "#27ae60", "keylogger_uygulama.py"),
    ("2. Ağ Tarayıcısı ve Port Analiz Aracı", "#2980b9", "port_tarayici_uygulama.py"),
    ("3. Parola Gücü, Sızıntı ve Üretici", "#8e44ad", "parola_analiz_uygulama.py"),
    ("4. Dosya Bütünlüğü İzleme Sistemi (FIM)", "#16a085", "dosya_butunlugu_uygulama.py"),
    ("5. Web Sitesi Güvenlik Kontrolcüsü", "#e67e22", "web_guvenlik_uygulama.py"),
]

for yazi, renk, dosya in araclar:
    buton = tk.Button(
        pencere,
        text=yazi,
        font=("Arial", 11, "bold"),
        bg=renk,
        fg="white",
        activebackground="#34495e",
        activeforeground="white",
        width=36,
        pady=10,
        cursor="hand2",
        relief="flat",
        command=lambda d=dosya: uygulama_baslat(d)
    )
    buton.pack(pady=7)

bilgi = tk.Label(
    pencere,
    text="5 Proje Tek Çatı Altında • Python & Tkinter",
    font=("Arial", 8),
    bg="#1e1e1e",
    fg="#7f8c8d"
)
bilgi.pack(side=tk.BOTTOM, pady=15)

pencere.mainloop()